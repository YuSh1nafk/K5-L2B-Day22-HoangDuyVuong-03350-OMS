import csv
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import double_pass_diff as dpd  # noqa: E402
from oms_lab.xmlio import write_images_xml  # noqa: E402

THR = yaml.safe_load((ROOT / "config/thresholds.yaml").read_text(encoding="utf-8"))
D1 = ROOT / "demo/checkpoints/D1_annotated.xml"
D2 = ROOT / "demo/checkpoints/D2_with_errors.xml"


def _person(bbox, **attrs):
    base = {"seat": "S3", "age": "adult", "belt": "unknown", "can_review": "false"}
    base.update(attrs)
    return {"label": "person", "bbox": bbox, "occluded": False, "attributes": base}


def _pose(seat, shift=0.0, state="visible"):
    points = [{"id": i, "x": 100 + i * 10 + shift, "y": 200.0, "state": "visible"} for i in range(1, 18)]
    points[0]["state"] = state
    return {"label": "person", "points": points, "attributes": {"seat": seat}}


def _write(tmp_path, name, boxes=(), poses=()):
    path = tmp_path / name
    write_images_xml([{"name": "img.jpg", "width": 960, "height": 640,
                       "boxes": list(boxes), "poses": list(poses)}], path)
    return path


def test_same_file_has_no_disagreement():
    assert dpd.compare(D1, D1, THR) == []
    summary = dpd.agreement_summary(D1, D1, THR)
    assert summary["agreement"] == 1.0 and summary["units"] > 0


def test_demo_error_checkpoint_is_reported():
    rows = dpd.compare(D1, D2, THR)
    assert rows, "D2 có lỗi cố ý nên phải có bất đồng với D1"
    assert all(name.startswith("d22_d") for name, _ in rows)
    assert dpd.agreement_summary(D1, D2, THR)["agreement"] < 1.0


def test_attribute_and_missing_box(tmp_path):
    a = _write(tmp_path, "a.xml", [_person([100, 100, 300, 500]), _person([600, 100, 900, 500], seat="S5")])
    b = _write(tmp_path, "b.xml", [_person([100, 100, 300, 500], age="child", can_review="true")])
    issues = [issue for _, issue in dpd.compare(a, b, THR)]
    assert any("age A=adult B=child" in issue for issue in issues)
    assert any("can_review" in issue for issue in issues)
    assert any(issue.startswith("chỉ A có person S5") for issue in issues)


def test_low_iou_flagged(tmp_path):
    a = _write(tmp_path, "a.xml", [_person([100, 100, 300, 500])])
    b = _write(tmp_path, "b.xml", [_person([100, 100, 300, 420])])
    issues = [issue for _, issue in dpd.compare(a, b, THR)]
    assert any("IoU A/B=0.80 dưới ngưỡng 0.85" in issue for issue in issues)


def test_pose_shift_state_and_missing_skeleton(tmp_path):
    a = _write(tmp_path, "a.xml", poses=[_pose("S3"), _pose("S5")])
    b = _write(tmp_path, "b.xml", poses=[_pose("S3", shift=8.0, state="occluded")])
    issues = [issue for _, issue in dpd.compare(a, b, THR)]
    assert "skeleton S3 điểm 1: trạng thái A=visible B=occluded" in issues
    assert any(issue.startswith("skeleton S3 điểm 2: lệch 8.0px") for issue in issues)
    assert "skeleton S5: A có 1, B có 0" in issues


def test_pose_within_tolerance_is_quiet(tmp_path):
    a = _write(tmp_path, "a.xml", poses=[_pose("S3")])
    b = _write(tmp_path, "b.xml", poses=[_pose("S3", shift=3.0)])
    assert dpd.compare(a, b, THR) == []


def test_cli_writes_review_log_columns(tmp_path):
    out = tmp_path / "log.csv"
    code = dpd.main(["--a", str(D1), "--b", str(D2), "--reviewer", "R", "--out", str(out)])
    assert code == 1
    with out.open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert tuple(rows[0].keys()) == dpd.COLUMNS
    assert {row["status"] for row in rows} == {"open"}
