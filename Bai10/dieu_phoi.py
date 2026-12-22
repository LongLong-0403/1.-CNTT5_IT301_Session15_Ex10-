"""Thứ tự lấy hàng cho kho Lazada theo mức ưu tiên và giờ đặt."""

LABELS = ["Hỏa tốc", "Nhanh", "Tiêu chuẩn"]
_LABEL_RANKS = {label.lower(): idx for idx, label in enumerate(LABELS)}


def priority_rank(label):
    """Hạng của mức ưu tiên (0 = Hỏa tốc, 1 = Nhanh, 2 = Tiêu chuẩn), không phân biệt hoa thường và khoảng trắng; sai thì -1."""
    if not isinstance(label, str):
        return -1
    normalized = label.strip().lower()
    return _LABEL_RANKS.get(normalized, -1)


def time_to_minutes(text):
    """Đổi "HH:MM" (00:00 đến 23:59) ra số phút từ 0 giờ; sai dạng thì -1."""
    if not isinstance(text, str) or len(text) != 5 or text[2] != ":":
        return -1
    hour_str, minute_str = text[:2], text[3:]
    if not (hour_str.isascii() and hour_str.isdigit() and minute_str.isascii() and minute_str.isdigit()):
        return -1
    hour = int(hour_str)
    minute = int(minute_str)
    if 0 <= hour <= 23 and 0 <= minute <= 59:
        return hour * 60 + minute
    return -1


def _insertion_sort(items):
    """Sắp xếp tăng dần tại chỗ bằng Insertion Sort.

    Chọn Insertion Sort vì dữ liệu kho gần như đã đúng thứ tự (chỉ vài đơn Hỏa tốc mới
    thêm ở cuối): các phần tử đã đúng chỗ chỉ tốn 1 phép so sánh (O(1)), giúp đạt O(n)
    trên dữ liệu gần xếp xong (tránh O(n^2) của Selection Sort và Bubble Sort).
    """
    for i in range(1, len(items)):
        current_item = items[i]
        j = i - 1
        # Dừng ngay khi gặp phần tử <= current_item: quyết định độ phức tạp O(n) ở trường hợp tốt nhất / gần xếp xong
        while j >= 0 and items[j] > current_item:
            items[j + 1] = items[j]
            j -= 1
        items[j + 1] = current_item


def dispatch_order(orders):
    """Các dòng thứ tự lấy hàng: đơn hợp lệ đã xếp, rồi các dòng "Bỏ qua ..." theo thứ tự nhận."""
    if not orders:
        return ["Không có đơn"]

    valid_orders = []
    skipped_lines = []

    for order_id, priority_label, order_time in orders:
        rank = priority_rank(priority_label)
        if rank == -1:
            skipped_lines.append(f"Bỏ qua {order_id}: mức ưu tiên '{priority_label}' không hợp lệ")
            continue

        minutes = time_to_minutes(order_time)
        if minutes == -1:
            skipped_lines.append(f"Bỏ qua {order_id}: giờ '{order_time}' không hợp lệ")
            continue

        # Tuple khóa (rank, minutes, order_id, order_time) cho phép so sánh đủ 3 quy tắc trong 1 phép so sánh
        valid_orders.append((rank, minutes, order_id, order_time))

    _insertion_sort(valid_orders)

    result_lines = [
        f"{order_id} | {LABELS[rank]} | {order_time}"
        for rank, _, order_id, order_time in valid_orders
    ]
    result_lines.extend(skipped_lines)
    return result_lines


if __name__ == "__main__":
    orders = [("LZ1001", "Tiêu chuẩn", "08:05"), ("LZ1002", "Nhanh", "08:20"),
              ("LZ1003", " hỏa tốc ", "08:40"), ("LZ1004", "Nhanh", "07:55"),
              ("LZ1005", "Siêu tốc", "08:00"), ("LZ1006", "Hỏa tốc", "08:40"),
              ("LZ1007", "Nhanh", "25:10"), ("LZ0999", "Hỏa tốc", "08:40")]
    for line in dispatch_order(orders):
        print(line)
    print(dispatch_order([]))
