# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thứ tự lên máy bay | Không có (đọc danh sách `passengers`: list `[mã, nhóm, ghế]`) | In từng dòng `i. VJxxxx \| Nhóm \| ghế xxX` theo thứ tự lên máy bay (số thứ tự từ 1) | Danh sách rỗng: `Không còn khách chờ`. Không sửa danh sách gốc khi chỉ xem. |
| 2. Check-in (`check_in`) | `ticket` (str), `group` (str), `seat` (str), danh sách `passengers` | Chuẩn hóa và thêm `[mã chuẩn, nhóm chuẩn, ghế chuẩn]`; trả mã vé đã viết hoa; `main` in `Đã check-in VJxxxx` | `Mã vé phải có dạng VJ và 4 chữ số` (sai định dạng). `Hành khách đã check-in: <mã>` (trùng mã). `Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường` (nhóm sai). `Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F` (ghế sai). `Ghế <ghế> đã có người` (trùng ghế, kể cả viết thường). Dữ liệu hợp lệ nhưng viết khác kiểu (`vj1007`, `thường`, `25d`) vẫn nhận và lưu chuẩn (`VJ1007`, `Thường`, `25D`). |
| 3. Mời k khách (`board`) | `k_text` (str) từ người dùng, danh sách `passengers` | Lấy k khách đầu theo thứ tự lên máy bay, xóa họ khỏi danh sách chờ; trả list mã vé; `main` in `Mời lên máy bay: <mã>, <mã>` | `Số khách phải từ 1 đến <n>` khi `k` = 0, k > số khách chờ, k là chữ/rỗng/âm. Nếu mời hết thì danh sách còn rỗng. |
| 4. Thoát | Chọn `4` | `Còn <n> khách chờ. Tạm biệt!` và kết thúc vòng lặp | Chọn menu sai (không phải 1-4): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` (không dừng chương trình). |

Ràng buộc chung: mọi lỗi dữ liệu ném `ValueError` ở hàm nghiệp vụ, `main.py` bắt và in `Lỗi: <thông báo>`. Hàm nghiệp vụ không gọi `input()`/`print()`. Không dùng `sort()`/`sorted()`.

## 2. Luồng chương trình

### Các bước (menu chính)
1. Khởi tạo `passengers = make_passengers()`.
2. Lặp vô hạn:
   - In menu (`show_menu()`).
   - Đọc lựa chọn (chuỗi), `strip()`.
   - Nếu `1`: gọi `boarding_order(passengers)` để lấy bản chép đã sắp, in danh sách hoặc `Không còn khách chờ`.
   - Nếu `2`: đọc mã vé, nhóm, ghế; gọi `check_in(...)`; in `Đã check-in ...` hoặc `Lỗi: ...`.
   - Nếu `3`: đọc `k`; gọi `board(passengers, k_text)`; in `Mời lên máy bay: ...` hoặc `Lỗi: ...`.
   - Nếu `4`: in `Còn {len(passengers)} khách chờ. Tạm biệt!` rồi `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`.
3. Quay lại bước 2 (trừ khi chọn 4).

### Mã giả
```text
passengers = make_passengers()
while true:
    show_menu()
    choice = input().strip()
    if choice == "1":
        ordered = boarding_order(passengers)
        if ordered rỗng: print "Không còn khách chờ"
        else: in từng dòng i. mã | nhóm | ghế
    else if choice == "2":
        đọc ticket, group, seat
        try: code = check_in(passengers, ticket, group, seat); print "Đã check-in " + code
        except ValueError e: print "Lỗi: " + e.message
    else if choice == "3":
        đọc k_text
        try: tickets = board(passengers, k_text); print "Mời lên máy bay: " + join(tickets)
        except ValueError e: print "Lỗi: " + e.message
    else if choice == "4":
        print "Còn {len(passengers)} khách chờ. Tạm biệt!"; break
    else:
        print "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
```

## 3. Khóa so sánh ba tiêu chí

Thứ tự cần có:
- Nhóm ưu tiên trước: `Hỗ trợ đặc biệt` (0) < `SkyBoss` (1) < `Thường` (2)  => so sánh tăng dần theo hạng nhóm.
- Trong cùng nhóm, hàng ghế **lớn hơn** (cuối máy bay) lên trước: `31` trước `12` => cần giảm dần theo hàng.
- Cùng hàng, chữ ghế nhỏ trước: `A` trước `F` => tăng dần theo chữ.

Vì Insertion sort so sánh bằng "lớn hơn" theo thứ tự tăng dần, ta chuyển tiêu chí "hàng giảm dần" thành một giá trị tăng dần bằng cách **đảo dấu hàng**:

```text
key(passenger) = (group_rank(group), -row, letter)
```

Ví dụ:
- `Thường 31A` -> `(2, -31, 'A')`
- `Thường 31F` -> `(2, -31, 'F')`  => A đứng trước F (đúng)
- `Thường 12C` -> `(2, -12, 'C')`  => -31 < -12 nên 31A/31F đứng trước 12C (đúng)
- `SkyBoss 2A` -> `(1, -2, 'A')`   => đứng trước nhóm Thường (đúng)

Cách này giữ được "hàng giảm dần" trong khi toàn bộ khóa so sánh theo chiều tăng dần thông thường.

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### Giải thuật (trên bản chép)
1. Tạo `ordered` là bản sao nông từng phần tử của `passengers` (không sửa danh sách gốc).
2. Với `i` từ 1 đến `n-1`:
   - `current = ordered[i]`, `current_key = key(current)`
   - `j = i - 1`
   - Trong khi `j >= 0` và `key(ordered[j]) > current_key`: dời `ordered[j]` sang phải (`ordered[j+1] = ordered[j]`), `j = j - 1`
   - Chèn `current` vào `ordered[j+1]`.
3. Trả về `ordered`.

Độ phức tạp: O(n^2) xấu nhất, nhưng gần O(n) khi danh sách gần như đã sắp (phù hợp check-in liên tục).

### Lưu đồ
```text
[Bắt đầu]
   |
[Tạo bản chép ordered]
   |
[i = 1]
   |
< i < n ? > --không--> [Trả về ordered] --> [Kết thúc]
   | có
[current = ordered[i], j = i-1]
   |
< j >= 0 và key(ordered[j]) > key(current) ? > --không--+
   | có                                                  |
[ordered[j+1] = ordered[j]; j = j-1]                     |
   |                                                     |
   +----(quay lại điều kiện while)                       |
                                                         |
[ordered[j+1] = current] <-------------------------------+
   |
[i = i + 1]
   |
(quay lại < i < n ? >)
```

### Chạy tay trên 6 khách mẫu

Dữ liệu ban đầu (theo thứ tự check-in):
`A=[VJ1001,Thường,12C], B=[VJ1002,SkyBoss,2A], C=[VJ1003,Thường,31F], D=[VJ1004,Hỗ trợ đặc biệt,18B], E=[VJ1005,Thường,31A], F=[VJ1006,SkyBoss,1C]`

Khóa:
- A: (2, -12, C)
- B: (1, -2,  A)
- C: (2, -31, F)
- D: (0, -18, B)
- E: (2, -31, A)
- F: (1, -1,  C)

Bước i=1, current=B (1,-2,A): A(2,-12,C) > B => dời A phải. Chèn B đầu.
`[B, A, C, D, E, F]`

Bước i=2, current=C (2,-31,F): A(2,-12,C) > C? (2,-12)>(2,-31) đúng => dời A. B(1,-2,A)>C? không. Chèn C sau B.
`[B, C, A, D, E, F]`

Bước i=3, current=D (0,-18,B): A>C? A(2,-12,C)>D(0,-18,B) đúng => dời A. C(2,-31,F)>D đúng => dời C. B(1,-2,A)>D đúng => dời B. Chèn D đầu.
`[D, B, C, A, E, F]`

Bước i=4, current=E (2,-31,A): A(2,-12,C)>E(2,-31,A)? (2,-12)>(2,-31) đúng => dời A. C(2,-31,F)>E(2,-31,A)? cùng (2,-31), F>A đúng => dời C. B(1,-2,A)>E? không. Chèn E sau B.
`[D, B, E, C, A, F]`

Bước i=5, current=F (1,-1,C): A(2,-12,C)>F(1,-1,C) đúng => dời A. C(2,-31,F)>F đúng => dời C. E(2,-31,A)>F đúng => dời E. B(1,-2,A)>F(1,-1,C)? cùng nhóm 1, -2 > -1 sai => dừng. Chèn F sau B.
`[D, B, F, E, C, A]`

Kết quả cuối:
`VJ1004 (Hỗ trợ đặc biệt,18B), VJ1002 (SkyBoss,2A), VJ1006 (SkyBoss,1C), VJ1005 (Thường,31A), VJ1003 (Thường,31F), VJ1001 (Thường,12C)`
