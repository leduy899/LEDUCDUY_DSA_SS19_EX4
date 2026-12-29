"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def _normalize_ticket(ticket):
    """Chuẩn hóa mã vé: bỏ khoảng trắng đầu/cuối và viết hoa."""
    return ticket.strip().upper()


def _is_valid_ticket(ticket):
    """Kiểm tra mã vé dạng VJ + 4 chữ số."""
    return len(ticket) == 6 and ticket[:2] == "VJ" and ticket[2:].isdigit()


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    seat = text.strip().upper()
    if len(seat) < 2 or len(seat) > 3:
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    row_text = seat[:-1]
    letter = seat[-1]
    if not row_text.isdigit() or letter < "A" or letter > "F":
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    row = int(row_text)
    if row < 1 or row > 40:
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    return (row, letter)


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    normalized = name.strip().lower()
    for index, group in enumerate(GROUPS):
        if group.lower() == normalized:
            return index
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def _normalize_group(name):
    """Trả về tên nhóm đúng dạng chuẩn."""
    normalized = name.strip().lower()
    for group in GROUPS:
        if group.lower() == normalized:
            return group
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    ticket_code = _normalize_ticket(ticket)
    if not _is_valid_ticket(ticket_code):
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")

    for passenger in passengers:
        if passenger[0] == ticket_code:
            raise ValueError(f"Hành khách đã check-in: {ticket_code}")

    group_name = _normalize_group(group)
    row, letter = parse_seat(seat)
    seat_name = f"{row}{letter}"

    for passenger in passengers:
        existing_row, existing_letter = parse_seat(passenger[2])
        if (existing_row, existing_letter) == (row, letter):
            raise ValueError(f"Ghế {seat_name} đã có người")

    passengers.append([ticket_code, group_name, seat_name])
    return ticket_code


def _boarding_key(passenger):
    """Khóa sắp xếp: nhóm tăng dần, hàng giảm dần, chữ ghế tăng dần."""
    rank = group_rank(passenger[1])
    row, letter = parse_seat(passenger[2])
    # Hàng lớn trước nên dùng -row để khi so sánh tăng dần cho đúng thứ tự.
    return (rank, -row, letter)


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    ordered = [item[:] for item in passengers]
    # Insertion sort trên bản chép.
    for i in range(1, len(ordered)):
        current = ordered[i]
        current_key = _boarding_key(current)
        j = i - 1
        while j >= 0 and _boarding_key(ordered[j]) > current_key:
            ordered[j + 1] = ordered[j]
            j -= 1
        ordered[j + 1] = current
    return ordered


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    text = k_text.strip()
    total = len(passengers)
    if not text.isdigit():
        raise ValueError(f"Số khách phải từ 1 đến {total}")
    k = int(text)
    if k < 1 or k > total:
        raise ValueError(f"Số khách phải từ 1 đến {total}")

    ordered = boarding_order(passengers)
    selected = ordered[:k]
    selected_tickets = [person[0] for person in selected]

    # Xóa đúng các khách đã mời khỏi danh sách gốc.
    remaining = []
    remove_counts = {}
    for ticket in selected_tickets:
        remove_counts[ticket] = remove_counts.get(ticket, 0) + 1
    for person in passengers:
        ticket = person[0]
        if remove_counts.get(ticket, 0) > 0:
            remove_counts[ticket] -= 1
        else:
            remaining.append(person)
    passengers[:] = remaining
    return selected_tickets
