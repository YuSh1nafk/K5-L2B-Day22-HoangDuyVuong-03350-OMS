# Báo cáo nhóm Day 22 OMS

Nhóm HoangDuyVuong — L2B ca chiều (`class-b`) — 1 thành viên, xem [TEAM.md](../../TEAM.md).

> **Trạng thái:** chưa nhận gói ảnh `class-b-student` (20 JPEG `d22_wb01`–`d22_wb20` và `data/prelabels/work_noisy.xml`) từ Lab Coach. Mọi phần không phụ thuộc gói đã làm. Bốn XML trong `exports/` và `qc/pack_manifest.jsonl` chưa có; không tạo nhãn giả cho ảnh chưa thấy. Khi có gói, làm tiếp theo mục [Việc còn lại khi có gói](#việc-còn-lại-khi-có-gói).

## Seat map và bộ dữ liệu

- Ca chiều, gói `class-b-student`, ảnh bài làm `d22_wb01.jpg`–`d22_wb20.jpg` (chưa cài).
- Seat map [`config/seat_maps/zoe_rear.json`](../../config/seat_maps/zoe_rear.json) (`zoe_rear_v1`): camera Renault Zoe nhìn băng sau. S1, S2 `not_present` — gán là `E_SEAT_LAYOUT`. S3 trái ảnh, S4 giữa, S5 phải ảnh đều `observable`. Ghế xác định theo chỗ hông đặt lên bệ, không theo đầu, tay hay tâm box.
- Dữ liệu SVIRO (DFKI), ảnh render `capture_kind=synthetic`, giấy phép CC BY-NC-SA 4.0 ([data/licenses/SVIRO.md](../../data/licenses/SVIRO.md), [docs/DATA_USAGE.md](../../docs/DATA_USAGE.md)). Không đưa ảnh lớp, ZIP, prelabel lên fork public (`.gitignore` chặn `d22_w*.jpg`, `data/prelabels/`, `*.zip`).
- `preflight` trả `OFFLINE_READY`, `images: ok`, `seat_map: zoe_rear_v1`.

Calibration trên 4 ảnh starter (ghi chú chi tiết giữ trên máy ở `work/calibration_notes.md`):

| Ảnh | Nhận định | Quy ước rút ra |
|---|---|---|
| `d22_c01` | `child_seat` S3 + `person` S3 child (trẻ sơ sinh trong ghế quay về sau), S4/S5 trống | Trẻ trên ghế trẻ: `age=child`, `can_review=true`. Đai ghế trẻ không phải dây xe ⇒ `belt=unknown`. Pose dự kiến `UNCERTAIN_SCOPE`. |
| `d22_c02` | `person` S3 adult, ảnh rất tối | Không đủ sáng để thấy dây chéo ⇒ `unknown`, không phải `not_fastened`. |
| `d22_c03` | `child_seat` S3 trống, không có người | Ghế trẻ trống vẫn gán. Khóa cài trên bệ là bộ phận xe, không gán `item`. |
| `d22_c04` | `person` S5 child + `child_seat` S5, rất tối | Tăng brightness trong CVAT trước khi chốt cạnh box và đếm điểm pose. |

Dây đỏ treo ở cột hai bên là dây chưa dùng, không làm bằng chứng `fastened`.

## Before/after và ca khó

Chưa có export `before`/`after` vì chưa có gói ảnh. Kế hoạch đối chiếu hai lượt gán độc lập (OMS `wb08`, `wb11`, `wb13`, `wb15`, `wb17`; pose `wb08`, `wb13`, `wb20`):

1. Lượt A gán trong task chính, lượt B gán trong task riêng, không mở XML của nhau cho tới khi cả hai đã export.
2. Reviewer chạy [`src/double_pass_diff.py`](../../src/double_pass_diff.py) để liệt kê bất đồng, mở từng ảnh để chốt, ghi vào `qc/review_log.csv` với trạng thái `fixed`/`confirmed`/`ignored`, rồi xuất `exports/after`.
3. Pose chưa đủ scope (dưới 6 điểm visible nhưng có mốc đầu) ghi `UNCERTAIN_SCOPE` kèm số điểm visible và lý do; không xóa box OMS.

Ca khó đã gặp khi calibration: trẻ sơ sinh quay về sau (`d22_c01`) — đầu chỉ thấy gáy, mũi/mắt/tai không thấy, hông và gối bị chăn che. Dự kiến không đạt 6 điểm visible ⇒ ghi `UNCERTAIN_SCOPE`.

Kiểm thử công cụ đối chiếu trên checkpoint demo (`D1_annotated` là lượt A, `D2_with_errors` là lượt B):

| Ảnh | Bất đồng công cụ báo |
|---|---|
| `d22_d01` | person S3: `seat` A=S3, B=S1 (S1 `not_present` ⇒ B sai) |
| `d22_d01` | person S3: `belt` A=unknown, B=fastened (không thấy dây chéo ⇒ B sai) |
| `d22_d01` | chỉ A có person S5 ⇒ B bỏ sót |
| `d22_d05` | chỉ A có person child S3 ⇒ B bỏ sót trẻ (theo rubric là Rework) |

Agreement box 7/10 = 0,70.

## QC và quyết định bàn giao

- [Phiếu QC 4](../../qc/qc_form.csv): 8 mục đang ghi `N/A` vì chưa có bản gán ảnh bài làm để kiểm; bằng chứng ghi rõ lý do.
- [Review log](../../qc/review_log.csv): chỉ giữ tiêu đề. Checker chỉ nhận tên ảnh có trong gói lớp, nên chưa ghi được dòng nào.
- **Quyết định đề xuất: Hold.** Căn cứ: thiếu bốn XML `exports/` và phiếu QC chưa có bằng chứng trên ảnh bài làm. Theo [rubric](../../RUBRIC.md#release-hold-và-rework), hồ sơ thiếu bằng chứng cần Hold cho tới khi bổ sung. Không đề xuất Release/Rework khi chưa có nhãn để tính tỷ lệ lỗi.

## Phân công và lệnh chạy lại

Phân công: [TEAM.md](../../TEAM.md) — một thành viên làm toàn bộ vai trò.

Lệnh đã chạy (PowerShell, từ gốc fork, `.venv` đã kích hoạt):

```text
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python -m oms_lab preflight --config config/lab.yaml
python src/double_pass_diff.py --a demo/checkpoints/D1_annotated.xml --b demo/checkpoints/D2_with_errors.xml
```

### Việc còn lại khi có gói

```text
python -m oms_lab install-pack --pack "../class-b-student"
python -m oms_lab normalize --input data/prelabels/work_noisy.xml --manifest work/images.jsonl --out work/noisy
python -m oms_lab check --input work/noisy --out reports/noisy --config config/lab.yaml
# tạo task CVAT OMS (segment 5) và Pose (segment 4), gán, export vào exports/before
python src/double_pass_diff.py --a passA/oms.xml --b passB/oms.xml --images d22_wb08.jpg d22_wb11.jpg d22_wb13.jpg d22_wb15.jpg d22_wb17.jpg --reviewer "Hoang Duy Vuong" --out work/double_pass_oms.csv
python src/double_pass_diff.py --a passA/pose.xml --b passB/pose.xml --images d22_wb08.jpg d22_wb13.jpg d22_wb20.jpg --reviewer "Hoang Duy Vuong" --out work/double_pass_pose.csv
python -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
python -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml
python -m oms_lab compare --before reports/before --after reports/after --out reports/compare
python -m oms_lab strip-metadata
python -m oms_lab verify-submission
```

`verify-submission` sẽ còn báo `TEAM.md: list 4 or 5 members` vì bài làm một người; đây là lỗi dự kiến.

## Bonus — công cụ đối chiếu hai lượt gán

[`src/double_pass_diff.py`](../../src/double_pass_diff.py) so hai XML CVAT 1.1 và in bất đồng, tùy chọn ghi CSV đúng cột `image,issue,status,reason,reviewer` với `status=open` để reviewer chốt. Dùng lại `oms_lab.match.match_boxes` (ghép greedy IoU ≥ 0,50, xuyên lớp) và `iou_pass_threshold` (0,70 / 0,85 theo cạnh ngắn) nên cùng quy tắc với grader. Pose ghép theo thuộc tính `seat` của skeleton, không dùng `shape_id`. Exit 1 nếu còn bất đồng.

Test: [`tests/test_double_pass_diff.py`](../../tests/test_double_pass_diff.py) — 7 ca (file trùng nhau, checkpoint demo có lỗi, khác thuộc tính và thiếu box, IoU dưới ngưỡng, pose lệch/khác trạng thái/thiếu skeleton, pose trong dung sai, CLI ghi đúng cột). Chạy `python -m pytest -q`.

Giới hạn: công cụ chỉ so hai bản gán với nhau, không biết bản nào đúng. Nếu hai người cùng bỏ sót một trẻ, công cụ không báo; reviewer vẫn phải nhìn ảnh. Nhiều skeleton cùng `seat` (người lớn bế trẻ) chỉ báo số lượng, không so từng điểm.
