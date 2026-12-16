# BT5 SS15 — Đếm chuyến tính thưởng tài xế Xanh SM

Sửa lỗi đếm lần đầu, gộp mã viết khác kiểu bằng `normalize`, dùng tra cứu
dict trực tiếp để đếm trung bình O(n) thay cho O(nk).

Yêu cầu Python 3.10 trở lên. Chạy ở thư mục repo:

```sh
python -m pip install -r requirements.txt
python dem_chuyen.py
python -m pytest -q
python do_thoi_gian.py
```

[PHAN_TICH.md](PHAN_TICH.md) có vết chạy tay mã cũ, giải thích lỗi, Big-O,
dữ liệu thử và số đo thực tế trước/sau. `do_thoi_gian.py` giữ hàm đối chứng
cũ để tái lập phép đo; số đo sẽ dao động theo máy và tải hệ thống.

Giữ nguyên `normalize`, `drivers_reaching`, kịch bản chạy thử và 5 test gốc.
Starter: [session-13-bang-bam/bai-05](https://github.com/cuongtm191221/it301-bai-tap-ve-nha/tree/main/session-13-bang-bam/bai-05).
Tên SS15 theo buổi trên LMS; starter gốc ghi Session 13.
