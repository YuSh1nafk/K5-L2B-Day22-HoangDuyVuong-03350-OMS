"""So sánh hai lượt gán độc lập (CVAT for images 1.1) và xuất bất đồng theo cột review log.

Dùng cho reviewer ở bước đối chiếu `w08`, `w11`, `w13`, `w15`, `w17` (OMS) và `w08`, `w13`, `w20` (pose).
Công cụ chỉ liệt kê chỗ hai người khác nhau. Reviewer vẫn mở ảnh để chốt bản đúng.

    python src/double_pass_diff.py --a passA/oms.xml --b passB/oms.xml \
        --images d22_wb08.jpg d22_wb11.jpg --reviewer "Ten" --out work/double_pass_oms.csv
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import yaml  # noqa: E402

from oms_lab.match import iou, match_boxes  # noqa: E402
from oms_lab.schema import iou_pass_threshold  # noqa: E402
from oms_lab.xmlio import parse_cvat_images  # noqa: E402

PERSON_ATTRS = ("seat", "age", "belt", "can_review")
OTHER_ATTRS = ("seat",)
COLUMNS = ("image", "issue", "status", "reason", "reviewer")


def _load(path: Path) -> dict[str, dict]:
    return {image["name"]: image for image in parse_cvat_images(path)["images"]}


def _boxes(image: dict | None) -> list[dict]:
    if not image:
        return []
    return [
        {**box, "annotation_uid": f"b{index}"}
        for index, box in enumerate(image["boxes"], start=1)
    ]


def _describe(box: dict) -> str:
    x1, y1, x2, y2 = box["bbox"]
    seat = box["attributes"].get("seat", "?")
    return f"{box['label']} {seat} [{x1:.0f},{y1:.0f},{x2:.0f},{y2:.0f}]"


def diff_boxes(name: str, a: dict | None, b: dict | None, thresholds: dict) -> list[str]:
    issues = []
    result = match_boxes(_boxes(a), _boxes(b), float(thresholds["association_iou"]))
    for pair in result["matches"]:
        box_a, box_b, score = pair["gold"], pair["pred"], pair["iou"]
        where = _describe(box_a)
        if box_a["label"] != box_b["label"]:
            issues.append(f"{where}: lớp A={box_a['label']} B={box_b['label']}")
            continue
        keys = PERSON_ATTRS if box_a["label"] == "person" else OTHER_ATTRS
        for key in keys:
            va = box_a["attributes"].get(key, "")
            vb = box_b["attributes"].get(key, "")
            if va.casefold() != vb.casefold():
                issues.append(f"{where}: {key} A={va or '-'} B={vb or '-'}")
        if box_a["occluded"] != box_b["occluded"]:
            issues.append(f"{where}: occluded A={int(bool(box_a['occluded']))} B={int(bool(box_b['occluded']))}")
        bar = iou_pass_threshold(box_a["bbox"], thresholds)
        if bar is not None and score < bar:
            issues.append(f"{where}: IoU A/B={score:.2f} dưới ngưỡng {bar:.2f}")
    for box in result["unmatched_gold"]:
        issues.append(f"chỉ A có {_describe(box)}")
    for box in result["unmatched_pred"]:
        issues.append(f"chỉ B có {_describe(box)}")
    return issues


def _poses_by_seat(image: dict | None) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for pose in (image or {}).get("poses", []):
        out.setdefault(pose["attributes"].get("seat") or "?", []).append(pose)
    return out


def diff_poses(name: str, a: dict | None, b: dict | None, thresholds: dict) -> list[str]:
    issues = []
    seats_a, seats_b = _poses_by_seat(a), _poses_by_seat(b)
    for seat in sorted(seats_a.keys() | seats_b.keys()):
        list_a, list_b = seats_a.get(seat, []), seats_b.get(seat, [])
        if len(list_a) != len(list_b):
            issues.append(f"skeleton {seat}: A có {len(list_a)}, B có {len(list_b)}")
        if len(list_a) != 1 or len(list_b) != 1:
            continue
        points_a = {pt["id"]: pt for pt in list_a[0]["points"]}
        points_b = {pt["id"]: pt for pt in list_b[0]["points"]}
        for pid in sorted(points_a.keys() | points_b.keys(), key=lambda v: (v is None, v)):
            pa, pb = points_a.get(pid), points_b.get(pid)
            if pa is None or pb is None:
                issues.append(f"skeleton {seat} điểm {pid}: chỉ {'A' if pb is None else 'B'} có")
                continue
            if pa["state"] != pb["state"]:
                issues.append(f"skeleton {seat} điểm {pid}: trạng thái A={pa['state']} B={pb['state']}")
                continue
            if pa["state"] == "outside":
                continue
            tol = thresholds["pose_visible_tol_px"] if pa["state"] == "visible" else thresholds["pose_occluded_tol_px"]
            dist = math.hypot(pa["x"] - pb["x"], pa["y"] - pb["y"])
            if dist > float(tol):
                issues.append(f"skeleton {seat} điểm {pid}: lệch {dist:.1f}px > {tol}px")
    return issues


def compare(path_a: Path, path_b: Path, thresholds: dict, images: list[str] | None = None) -> list[tuple[str, str]]:
    data_a, data_b = _load(path_a), _load(path_b)
    names = sorted(images or (data_a.keys() | data_b.keys()))
    rows = []
    for name in names:
        a, b = data_a.get(name), data_b.get(name)
        if a is None or b is None:
            rows.append((name, f"ảnh chỉ có trong {'B' if a is None else 'A'}"))
            continue
        for issue in diff_boxes(name, a, b, thresholds) + diff_poses(name, a, b, thresholds):
            rows.append((name, issue))
    return rows


def agreement_summary(path_a: Path, path_b: Path, thresholds: dict, images: list[str] | None = None) -> dict:
    data_a, data_b = _load(path_a), _load(path_b)
    names = sorted(images or (data_a.keys() & data_b.keys()))
    matched = total = 0
    for name in names:
        boxes_a, boxes_b = _boxes(data_a.get(name)), _boxes(data_b.get(name))
        result = match_boxes(boxes_a, boxes_b, float(thresholds["association_iou"]))
        total += len(result["matches"]) + len(result["unmatched_gold"]) + len(result["unmatched_pred"])
        matched += sum(
            1 for pair in result["matches"]
            if not diff_boxes(name, {"boxes": [pair["gold"]]}, {"boxes": [pair["pred"]]}, thresholds)
        )
    return {"units": total, "agree": matched, "agreement": round(matched / total, 4) if total else None}


def write_review_rows(rows: list[tuple[str, str]], out: Path, reviewer: str) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(COLUMNS)
        for image, issue in rows:
            writer.writerow((image, f"Bất đồng hai lượt: {issue}", "open", "Chờ reviewer đối chiếu ảnh gốc", reviewer))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--a", required=True, type=Path, help="XML của người gán thứ nhất")
    parser.add_argument("--b", required=True, type=Path, help="XML của người gán thứ hai")
    parser.add_argument("--images", nargs="*", help="chỉ so các ảnh này (tên JPEG gốc)")
    parser.add_argument("--thresholds", type=Path, default=ROOT / "config/thresholds.yaml")
    parser.add_argument("--reviewer", default="reviewer")
    parser.add_argument("--out", type=Path, help="CSV cùng cột với qc/review_log.csv")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    thresholds = yaml.safe_load(args.thresholds.read_text(encoding="utf-8"))
    rows = compare(args.a, args.b, thresholds, args.images)
    summary = agreement_summary(args.a, args.b, thresholds, args.images)
    for image, issue in rows:
        print(f"{image}\t{issue}")
    print(f"box units={summary['units']} agree={summary['agree']} agreement={summary['agreement']}")
    if args.out:
        write_review_rows(rows, args.out, args.reviewer)
    return 1 if rows else 0


if __name__ == "__main__":
    raise SystemExit(main())
