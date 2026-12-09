# Báo cáo cá nhân Day 22 OMS

Hoang Duy Vuong — MSSV 2A202603350 — L2B, ca chiều (`class-b`). Làm cá nhân, có dùng AI (Claude Code) theo cho phép của Lab Coach; mọi nhận định trên ảnh do tôi kiểm lại.

## Phần việc phụ trách

- Toàn bộ vai trò A–E trong [gợi ý chia việc](../../STUDENT_LAB.md#gợi-ý-chia-việc-nhóm-5) vì nhóm chỉ có một người.
- Setup môi trường: `.venv`, `pytest` (40 test pass), `preflight` trả `OFFLINE_READY`.
- Calibration 4 ảnh `d22_c01`–`d22_c04`: lớp, ghế, belt, ghế trẻ trống, dự kiến scope pose. Ghi chú giữ trên máy tại `work/calibration_notes.md` theo quy định không đưa tệp calibration vào fork.
- Phần ảnh bài làm `d22_wb01`–`d22_wb20` (OMS 20 ảnh, pose 8 ảnh): **chưa làm được** vì chưa nhận gói `class-b-student` và `work_noisy.xml`. Không tạo XML giả cho ảnh chưa thấy.
- Công cụ bonus [`src/double_pass_diff.py`](../../src/double_pass_diff.py) và test [`tests/test_double_pass_diff.py`](../../tests/test_double_pass_diff.py).

## Đóng góp và kiểm chéo

- Vì không có người gán thứ hai, tôi viết công cụ so hai lượt gán để thay một phần việc đối chiếu thủ công của reviewer: ghép box theo IoU ≥ 0,50 như grader, báo khác lớp, khác `seat`/`age`/`belt`/`can_review`/`occluded`, IoU dưới ngưỡng theo cạnh ngắn, box chỉ một bên có; với pose thì ghép skeleton theo `seat`, báo khác trạng thái điểm và lệch quá 5 px (visible) hoặc 20 px (occluded). Đầu ra đúng cột của `qc/review_log.csv`.
- Ca đã giải quyết khi calibration: `d22_c01` — trẻ sơ sinh nằm trong ghế quay về sau. Chọn `person` S3 `age=child`, `can_review=true`, `belt=unknown` vì đai của ghế trẻ không phải dây xe chéo vai–hông; vẫn gán `child_seat` S3. Pose dự kiến `UNCERTAIN_SCOPE` (mũi/mắt không thấy, hông/gối bị chăn che) nên giữ box OMS và ghi lý do thay vì xóa.
- Ca thứ hai: `d22_c03` — ghế sơ sinh trống vẫn gán `child_seat` S3 (câu QC 2); khóa cài trên bệ ghế là bộ phận xe, không gán `item`.

## Bằng chứng

- Chạy công cụ trên checkpoint demo: `python src/double_pass_diff.py --a demo/checkpoints/D1_annotated.xml --b demo/checkpoints/D2_with_errors.xml` cho 4 bất đồng (`d22_d01` seat S3→S1, belt unknown→fastened, thiếu person S5; `d22_d05` thiếu person child S3), agreement box 7/10 = 0,70.
- Ghi chú calibration: `work/calibration_notes.md` (trên máy).
- [Báo cáo nhóm](group_report.md), [TEAM.md](../../TEAM.md), [phiếu QC](../../qc/qc_form.csv), [review log](../../qc/review_log.csv).
