# Mã bài làm

Đặt mã công cụ hoặc thí nghiệm bonus trong thư mục này nếu nhóm thực hiện. Ghi lệnh chạy, đầu vào và kết quả có thể tái hiện trong báo cáo.

## Bonus: `double_pass_diff.py`

So hai lượt gán độc lập (CVAT for images 1.1) và liệt kê bất đồng theo cột của `qc/review_log.csv`.

```text
python src/double_pass_diff.py --a <lượt_A.xml> --b <lượt_B.xml> [--images d22_wb08.jpg ...] [--reviewer TEN] [--out work/double_pass.csv]
```

- Box: ghép greedy IoU ≥ 0,50 bằng `oms_lab.match`, báo khác lớp, `seat`, `age`, `belt`, `can_review`, `occluded`, IoU dưới ngưỡng 0,70/0,85 theo cạnh ngắn, box chỉ một bên có.
- Pose: ghép skeleton theo thuộc tính `seat`, báo khác số skeleton, khác trạng thái điểm, lệch quá 5 px (visible) hoặc 20 px (occluded).
- Exit 0 khi hai bản khớp, 1 khi còn bất đồng. Test: `python -m pytest -q tests/test_double_pass_diff.py`.
- Ví dụ tái hiện: `python src/double_pass_diff.py --a demo/checkpoints/D1_annotated.xml --b demo/checkpoints/D2_with_errors.xml` cho 4 bất đồng, agreement 0,70.
