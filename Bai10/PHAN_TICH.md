# Phân tích và thiết kế: thứ tự lấy hàng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `priority_rank` | `label` (`str`): tên mức ưu tiên | `int`: `0` (Hỏa tốc), `1` (Nhanh), `2` (Tiêu chuẩn) | Bẫy 1: viết hoa/thường, thừa khoảng trắng hai đầu vẫn trả về đúng hạng (`0, 1, 2`).<br>Bẫy 2: nhãn lạ như `"Siêu tốc"`, `""` trả về `-1`. |
| `time_to_minutes` | `text` (`str`): giờ đặt dạng `"HH:MM"` | `int`: số phút từ `00:00` (từ `0` đến `1439`) | Bẫy 2: sai định dạng hoặc vượt giới hạn (`"24:00"`, `"8:05"`, `"07:60"`, `"ab:cd"`) trả về `-1`. |
| `dispatch_order` | `orders` (`list` các tuple `(mã, mức ưu tiên, giờ)`) | `list[str]`: danh sách đơn hợp lệ đã sắp xếp dạng `"mã \| Mức chuẩn \| HH:MM"`, sau đó là các đơn bị bỏ qua theo thứ tự nhận | Bẫy 1: in lại đúng tên mức chuẩn.<br>Bẫy 2: kiểm tra mức ưu tiên trước rồi tới giờ, đơn sai đưa vào dòng `"Bỏ qua ..."`.<br>Bẫy 3: trùng mức và giờ thì xếp theo mã tăng dần.<br>Bẫy 4: không sửa list `orders` gốc; rỗng thì trả về `["Không có đơn"]`.<br>Bẫy 5: 5.003 đơn chạy xong dưới 1 giây. |

## 2. Dữ liệu dùng để so sánh hai đơn

Mỗi đơn hợp lệ sau khi kiểm tra xong sẽ đổi thành một tuple 4 phần tử: `(rank, minutes, order_id, order_time)`.
- `rank` là số `0, 1, 2` ứng với Hỏa tốc, Nhanh, Tiêu chuẩn.
- `minutes` là giờ đặt đổi ra số phút.
- `order_id` là mã đơn hàng.
- `order_time` giữ lại chuỗi `"HH:MM"` ban đầu để lúc sau in ra.

Vì Python so sánh tuple lần lượt từ trái sang phải, nên chỉ cần so sánh `don_a < don_b` là đã xét đủ cả 3 quy tắc: mức ưu tiên trước, rồi tới giờ đặt, rồi tới mã đơn.

Mã giả:
```text
Hàm tạo khóa(mã, mức, giờ):
    rank = priority_rank(mức)
    minutes = time_to_minutes(giờ)
    trả về (rank, minutes, mã, giờ)

// So sánh 2 đơn hợp lệ: don_a < don_b
```

## 3. Chọn thuật toán

Với dữ liệu Bẫy 5 (`n = 5.003`, 5.000 đơn Tiêu chuẩn đã xếp sẵn + 3 đơn Hỏa tốc ở cuối):

| Thuật toán | Số phép so sánh ước lượng (Bẫy 5) | Nhận xét |
|---|---|---|
| Selection | khoảng 12,5 triệu (`n*(n-1)/2`) | Luôn duyệt hết phần còn lại ở mọi lượt nên vẫn là O(n^2), chạy chậm. |
| Bubble (có cờ) | khoảng 12,5 triệu | Phải chạy tầm 5.000 lượt mới đẩy hết 3 đơn Hỏa tốc lên đầu, vẫn là O(n^2). |
| Insertion | khoảng 15.000 (`3 * 5.000`) | 5.000 đơn đầu gần như không phải dịch, chỉ 3 đơn cuối dịch lên đầu nên rất nhanh. |

**Chọn Insertion Sort** vì đặc thù kho Lazada là danh sách đơn hàng gần như đã đúng thứ tự, chỉ thêm vài đơn Hỏa tốc mới vào cuối. Insertion Sort xử lý dữ liệu gần xếp xong rất nhanh, đạt yêu cầu dưới 1 giây ở Bẫy 5.

**Bubble sort có cờ dừng sớm có nhanh không?**
Không nhanh. Vì 3 đơn Hỏa tốc (nhỏ nhất) nằm ở cuối danh sách, mỗi lượt duyệt của Bubble sort chỉ đẩy chúng nhích sang trái được đúng 1 vị trí. Do đó cần tới khoảng 5.000 lượt mới đưa được lên đầu rồi cờ dừng mới bật, số phép so sánh vẫn cỡ hàng chục triệu.

## 4. Giải thuật từng bước và lưu đồ

Các bước của `dispatch_order(orders)`:
- **B1**: Nếu `orders` rỗng thì trả về `["Không có đơn"]`.
- **B2**: Tạo 2 list mới `valid_orders = []` và `skipped_lines = []`.
- **B3**: Duyệt từng đơn `(order_id, priority_label, order_time)` trong `orders`:
  - Gọi `priority_rank(priority_label)`. Nếu bằng `-1` thì thêm dòng báo lỗi mức ưu tiên vào `skipped_lines` và bỏ qua đơn này.
  - Gọi `time_to_minutes(order_time)`. Nếu bằng `-1` thì thêm dòng báo lỗi giờ vào `skipped_lines` và bỏ qua đơn này.
  - Nếu hợp lệ thì thêm `(rank, minutes, order_id, order_time)` vào `valid_orders`.
- **B4**: Sắp xếp `valid_orders` tăng dần bằng Insertion Sort.
- **B5**: Đổi từng phần tử trong `valid_orders` sang chuỗi `"mã | Mức chuẩn | giờ"`.
- **B6**: Nối `skipped_lines` vào cuối rồi trả về kết quả.

Lưu đồ:
```text
[Bắt đầu] -> <orders rỗng?> --(Có)--> [Trả về ["Không có đơn"]]
                  | (Không)
                  v
       [Duyệt từng đơn trong orders]
        |-- mức ưu tiên sai --> thêm vào skipped_lines
        |-- giờ đặt sai ------> thêm vào skipped_lines
        |-- hợp lệ -----------> thêm tuple vào valid_orders
                  |
                  v
       [Insertion Sort trên valid_orders]
                  |
                  v
       [Định dạng chuỗi + nối skipped_lines] -> [Trả về kết quả]
```

## 5. Chạy tay kịch bản

Sau khi lọc 8 đơn trong kịch bản chạy thử:
- Đơn bị bỏ qua: `LZ1005` (mức `'Siêu tốc'`), `LZ1007` (giờ `'25:10'`).
- Danh sách đơn hợp lệ ban đầu (6 đơn):
  `[LZ1001(2,485), LZ1002(1,500), LZ1003(0,520), LZ1004(1,475), LZ1006(0,520), LZ0999(0,520)]`

Các lượt Insertion Sort:
- **Lượt 1** (xét `LZ1002`): `[LZ1002, LZ1001, LZ1003, LZ1004, LZ1006, LZ0999]`
- **Lượt 2** (xét `LZ1003`): `[LZ1003, LZ1002, LZ1001, LZ1004, LZ1006, LZ0999]`
- **Lượt 3** (xét `LZ1004`): `[LZ1003, LZ1004, LZ1002, LZ1001, LZ1006, LZ0999]`
- **Lượt 4** (xét `LZ1006`): `[LZ1003, LZ1006, LZ1004, LZ1002, LZ1001, LZ0999]`
- **Lượt 5** (xét `LZ0999`): `[LZ0999, LZ1003, LZ1006, LZ1004, LZ1002, LZ1001]`

Ghép thêm 2 dòng bỏ qua ở cuối ra đúng kết quả đề bài yêu cầu.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `[("LZ1", " hỏa tốc ", "09:00"), ("LZ2", "NHANH", "08:00")]` (Bẫy 1) | `["LZ1 \| Hỏa tốc \| 09:00", "LZ2 \| Nhanh \| 08:00"]` | Đúng như mong đợi |
| `[("LZ5", "Siêu tốc", "08:00"), ("LZ6", "Nhanh", "25:10"), ("LZ7", "Nhanh", "08:00")]` (Bẫy 2) | `["LZ7 \| Nhanh \| 08:00", "Bỏ qua LZ5: mức ưu tiên 'Siêu tốc' không hợp lệ", "Bỏ qua LZ6: giờ '25:10' không hợp lệ"]` | Đúng (`pytest` pass) |
| `time_to_minutes` với `"24:00"`, `"8:05"`, `"07:60"`, `"ab:cd"` (Bẫy 2) | Đều trả về `-1` | Đúng (`pytest` pass) |
| `[("LZ1006", "Hỏa tốc", "08:40"), ("LZ0999", "hỏa tốc", "08:40"), ("LZ1003", "Hỏa tốc", "08:40")]` (Bẫy 3) | `["LZ0999 \| Hỏa tốc \| 08:40", "LZ1003 \| Hỏa tốc \| 08:40", "LZ1006 \| Hỏa tốc \| 08:40"]` | Đúng (`pytest` pass) |
| `dispatch_order([])` và kiểm tra `orders` sau khi gọi (Bẫy 4) | `["Không có đơn"]`, list gốc không đổi | Đúng (`pytest` pass) |
| 5.000 đơn Tiêu chuẩn đã xếp + 3 đơn Hỏa tốc ở cuối (Bẫy 5) | 3 đơn Hỏa tốc lên đầu, tổng 5.003 dòng, chạy < 1s | Đúng, chạy xong trong 0.03s |

## 7. Độ phức tạp

Gọi `n` là số đơn hàng trong `orders`:
- **Thời gian tốt nhất**: `O(n)`. Khi các đơn đã đúng thứ tự sẵn, vòng lặp `while` của Insertion Sort chỉ kiểm tra 1 lần rồi dừng ngay; bước lọc và định dạng đều là `O(n)`.
- **Thời gian xấu nhất**: `O(n^2)`. Khi danh sách bị đảo ngược hoàn toàn, Insertion Sort phải dịch chuyển gần hết các phần tử ở mỗi lượt.
- **Bộ nhớ phụ**: `O(n)`. Do không được sửa trực tiếp list `orders` nên phải tạo các list mới (`valid_orders`, `skipped_lines`, `result_lines`) để chứa dữ liệu đầu ra.
