# Phân tích lỗi: đếm chuyến tính thưởng tài xế Xanh SM

## 1. Chạy tay kịch bản bằng mã hiện tại (trước khi sửa)

Khởi đầu `counts = {}`. Bảng giữ nguyên khoảng trắng trong các khóa
`'tx1001 '` và `' TX1002'`, đúng như bản cũ chưa gọi `normalize`.

| Dòng | Mã trong nhật ký | `counts` sau dòng |
|---|---|---|
| 1 | `'TX1001'` | `{'TX1001': 2}` |
| 2 | `'TX1002'` | `{'TX1001': 2, 'TX1002': 2}` |
| 3 | `'tx1001 '` | `{'TX1001': 2, 'TX1002': 2, 'tx1001 ': 2}` |
| 4 | `'TX1003'` | `{'TX1001': 2, 'TX1002': 2, 'tx1001 ': 2, 'TX1003': 2}` |
| 5 | `'TX1001'` | `{'TX1001': 3, 'TX1002': 2, 'tx1001 ': 2, 'TX1003': 2}` |
| 6 | `' TX1002'` | `{'TX1001': 3, 'TX1002': 2, 'tx1001 ': 2, 'TX1003': 2, ' TX1002': 2}` |
| 7 | `'TX1004'` | `{'TX1001': 3, 'TX1002': 2, 'tx1001 ': 2, 'TX1003': 2, ' TX1002': 2, 'TX1004': 2}` |
| 8 | `'TX1001'` | `{'TX1001': 4, 'TX1002': 2, 'tx1001 ': 2, 'TX1003': 2, ' TX1002': 2, 'TX1004': 2}` |

`drivers_reaching(counts, 2)` của bản cũ trả cả sáu khóa:
`['TX1001', 'TX1002', 'tx1001 ', 'TX1003', ' TX1002', 'TX1004']`.
Tài xế chạy một chuyến bị tính hai chuyến; cùng một tài xế bị tách thành
nhiều khóa, làm sai kết quả trả thưởng.

## 2. Lỗi đếm lần đầu và cách sửa

Dòng gây lệch là `counts[code] = counts.get(code, 1) + 1`. Khi khóa chưa
có, `get` trả giá trị mặc định 1; cộng thêm 1 thành 2. Trước chuyến đầu
tiên, số chuyến đúng phải là 0 nên giá trị mặc định phải là 0.

Mỗi mã được chuẩn hóa trước khi dùng làm khóa, sau đó dùng cùng một phép
cập nhật cho cả tài xế mới và tài xế đã có:

```python
counts = {}
for code in log:
    code = normalize(code)
    counts[code] = counts.get(code, 0) + 1
return counts
```

Không cần câu `if`: `get(code, 0)` đã xử lý trường hợp chưa có khóa.
Giữ nguyên `normalize`, `drivers_reaching`, test gốc và kịch bản chạy thử.

## 3. Chi phí của `in list(counts)`

Với k khóa hiện có, `list(counts)` duyệt và sao chép k tham chiếu sang list
mới: O(k) thời gian và O(k) bộ nhớ tạm. Phép `code in ...` trên list lại
so sánh tuần tự tối đa k khóa: O(k). Cả điều kiện vẫn O(k), kể cả khi khóa
cần tìm đứng đầu, vì việc tạo list luôn phải đi hết k khóa.

Với n dòng và tối đa k tài xế khác nhau, bản cũ tốn O(nk) thời gian
(theo số phép xử lý mã có độ dài bị chặn). Khi k = n/5 tăng theo n,
O(nk) trở thành O(n²), nên nhật ký lớn chạy rất lâu.

Nếu giữ `if`, điều kiện đúng là `code in counts`, trung bình O(1) nhờ
bảng băm, sau khi `code = normalize(code)`. Bản sửa bỏ luôn `if`, dùng
`counts.get` và phép gán dict: trung bình O(1) cho mỗi dòng, O(n) cả hàm.
Đây là độ phức tạp trung bình của bảng băm, không phải bảo đảm trường hợp
xấu nhất nếu các khóa va chạm băm bất thường.

Nếu tính cả độ dài chuỗi L thay vì xem mã ngắn là hằng số, chuẩn hóa và
băm chuỗi tốn O(L); bản sửa tốn O(nL) trung bình, chính xác hơn là tuyến
tính theo tổng số ký tự của nhật ký.

## 4. Số đo khi n gấp đôi

Đo thực tế ngày 16/12/2026, CPython 3.12.16, Darwin arm64. Chạy
`python do_thoi_gian.py`, lấy trung vị 5 lượt `timeit`, `number=1`.
Nhật ký được dựng trước khi tính giờ, k = n/5; mỗi tài xế lặp lại năm lần,
mã dạng `TX%05d`. Mỗi lượt gọi hàm tạo dict đếm mới.

Hàm `count_trips_legacy` trong tệp đo giữ nguyên thân hàm của starter
(bao gồm lỗi đếm), chỉ dùng đối chứng. Đo bản cũ tại ba kích thước mà đề yêu cầu.

| n (dòng) | k (tài xế) | Bản cũ (ms) | Tỉ lệ với n trước | Bản sửa (ms) | Tỉ lệ với n trước |
|---:|---:|---:|---:|---:|---:|
| 10.000 | 2.000 | 131.2152 | — | 0.9647 | — |
| 20.000 | 4.000 | 531.6638 | 4,05× | 1.9963 | 2,07× |
| 40.000 | 8.000 | 2183.3481 | 4,11× | 4.0443 | 2,03× |

Khi n gấp đôi và k cũng gấp đôi, bản cũ tăng khoảng 4 lần, phù hợp O(n²);
bản sửa tăng khoảng 2 lần, phù hợp O(n). Các tỉ lệ có thể dao động do tải
máy, cấp phát và bộ nhớ đệm. Số đo là bằng chứng thực nghiệm, còn kết luận
Big-O dựa vào số thao tác.

Nhật ký 200.000 dòng, 40.000 tài xế: bản sửa đo được **22.9367 ms
(0,022937 giây)**, thấp hơn yêu cầu 2 giây. Kiểm tra toàn bộ 40.000 giá trị
đều bằng 5. Bộ test gốc cũng kiểm tra giới hạn 2 giây này và đã đạt.

## 5. Chuẩn hóa ở đâu

Phải gọi `code = normalize(code)` ngay trong vòng lặp, **trước** cả tra
cứu và gán vào dict. Như vậy `TX1001`, `tx1001 ` và ` Tx1001` dùng chung
khóa `TX1001`.

Nếu chỉ chuẩn hóa lúc in, việc đếm và lọc thưởng đã dùng các khóa khác
nhau, nên không tự cộng lại số chuyến. Các dòng có thể in ra cùng một mã
nhưng có số chuyến tách rời. Nếu cố dựng dict mới khi in bằng phép gán
trực tiếp, khóa trùng có thể ghi đè nhau, vẫn mất chuyến.

## 6. Thứ tự khóa

Với nhật ký mẫu sau khi sửa:

```text
{'TX1001': 4, 'TX1002': 2, 'TX1003': 1, 'TX1004': 1}
```

Thứ tự khóa là `TX1001`, `TX1002`, `TX1003`, `TX1004`: thứ tự lần đầu
xuất hiện của **mã đã chuẩn hóa**. Dict Python giữ thứ tự thêm khóa; cập
nhật giá trị của khóa đã có không đưa khóa xuống cuối. `drivers_reaching`
duyệt dict theo thứ tự đó và chỉ giữ mã đạt ngưỡng nên không cần sắp xếp,
vẫn trả thứ tự ổn định `['TX1001', 'TX1002']` khi target = 2.

## 7. Bộ nhớ phụ

`count_trips` lưu một khóa chuẩn hóa và một số đếm cho mỗi tài xế: O(k)
bộ nhớ cho kết quả, không cần giữ lại từng chuyến. Ngoài dict kết quả chỉ
có một mã chuẩn hóa đang xét và biến lặp: O(1) nếu mã dài cố định, O(L)
nếu tính theo độ dài mã. Nếu tính số ký tự của toàn bộ khóa, dict dùng
O(kL) bộ nhớ. Nhật ký đầu vào không được sửa hay sao chép.

Đổi bộ nhớ O(k) lấy tra cứu trung bình O(1) là đáng vì k nhỏ hơn n và
nhóm cần đúng một bộ đếm cho mỗi tài xế để chi thưởng. Loại bỏ list khóa
tạm còn tránh tạo rồi hủy O(k) tham chiếu ở mỗi dòng nhật ký.

`drivers_reaching` tốn O(k) thời gian để duyệt counts và O(r) bộ nhớ cho
list kết quả, với r là số tài xế đạt ngưỡng.

## 8. Năm bộ dữ liệu thử

Mỗi dòng ghi kết quả mong đợi theo đặc tả; cột cuối là kết quả chạy thật
của bản sửa (đã so sánh bằng assert).

| Trường hợp | Nhật ký / target | Kết quả mong đợi | Sau khi sửa |
|---|---|---|---|
| Nhật ký rỗng | `[]`, target = 2 | counts `{}`, đạt thưởng `[]` | `{}`, `[]` — đạt |
| Một dòng | `['TX1003']`, target = 2 | `{'TX1003': 1}`, `[]` | `{'TX1003': 1}`, `[]` — đạt |
| Một mã viết ba kiểu | `['TX1001', 'tx1001 ', ' Tx1001']`, target = 3 | `{'TX1001': 3}`, `['TX1001']` | `{'TX1001': 3}`, `['TX1001']` — đạt |
| Ngưỡng đúng số chuyến | `['TX1002', 'TX1001', 'TX1002', 'TX1001']`, target = 2 | `{'TX1002': 2, 'TX1001': 2}`, `['TX1002', 'TX1001']` | Đúng counts và đúng thứ tự — đạt |
| Không ai đạt | `['TX1001', 'TX1002', 'TX1001']`, target = 3 | `{'TX1001': 2, 'TX1002': 1}`, `[]` | `{'TX1001': 2, 'TX1002': 1}`, `[]` — đạt |

Chạy `python dem_chuyen.py` in đúng:

```text
Số chuyến: {'TX1001': 4, 'TX1002': 2, 'TX1003': 1, 'TX1004': 1}
Đạt thưởng (từ 2 chuyến): ['TX1001', 'TX1002']
Nhật ký lớn: 200000 dòng, 40000 tài xế, TX00007 chạy 5 chuyến
```

`python -m pytest -q`: **5 passed** (5 test gốc giữ nguyên).
