# Phân tích và thiết kế: lượt dùng mã khuyến mãi

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_code(code, max_uses)` | `code` (`str`), `max_uses` (`int`) | `"Đã thêm mã <MÃ> (<k> lượt)"` (`code` được chuẩn hóa in hoa, bỏ khoảng trắng) | Bẫy 3/4 (trùng mã kể cả khác chữ hoa/thường): `"Mã đã tồn tại: <MÃ>"`, không ghi đè lượt. Bẫy 4 (`max_uses < 1`, hoặc `bool`/không nguyên): `"Số lượt không hợp lệ: <max_uses>"`. |
| `use(customer, code)` | `customer` (`str`), `code` (`str`) | `"Áp dụng <MÃ> cho <KHÁCH> (còn <r> lượt)"`, đồng thời trừ `1` lượt và thêm `(KHÁCH, MÃ)` vào tập đã dùng | Bẫy 3: chuẩn hóa cả hai đầu vào trước khi kiểm tra. Mã chưa có: `"Mã không tồn tại: <MÃ>"`. Bẫy 1 (cùng khách dùng lại): `"<KHÁCH> đã dùng mã <MÃ>"` (vẫn dùng được mã khác). Bẫy 2 (hết lượt): `"Mã <MÃ> đã hết lượt"`, không bao giờ âm. Bẫy 5: xử lý 100.000 yêu cầu < 2 giây. |
| `remaining(code)` | `code` (`str`) | Số nguyên (`int` >= `0`): số lượt còn lại của mã | Mã không tồn tại (kể cả viết thường/thừa dấu cách): trả `-1`. |

## 2. Chạy tay use của kịch bản

Sau 3 lệnh `add_code`: `_remaining = {'XANH50': 2}`, `_used = set()`.

| Lệnh `use` | Lượt còn lại `XANH50` | Tập `(khách, mã)` đã dùng (`_used`) | Thông báo |
|---|---:|---|---|
| `use("KH001", "XANH50")` | `1` | `{('KH001', 'XANH50')}` | `Áp dụng XANH50 cho KH001 (còn 1 lượt)` |
| `use("kh001", " xanh50")` | `1` | `{('KH001', 'XANH50')}` | `KH001 đã dùng mã XANH50` |
| `use("KH002", "XANH50")` | `0` | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` | `Áp dụng XANH50 cho KH002 (còn 0 lượt)` |
| `use("KH003", "XANH50")` | `0` | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` | `Mã XANH50 đã hết lượt` |
| `use("KH003", "TET2026")` | `0` | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` | `Mã không tồn tại: TET2026` |

## 3. Thiết kế dữ liệu, khóa tuple

- **Để trả lời "mã còn mấy lượt" trong `O(1)` trung bình:** dùng `dict` `self._remaining` ánh xạ `<mã_chuẩn_hóa> -> <số_lượt_còn_lại>`. Tra cứu và trừ `1` đều chỉ qua hàm băm trong `O(1)` trung bình.
- **Để trả lời "khách đã dùng mã này chưa" trong `O(1)` trung bình:** dùng `set` `self._used` lưu từng cặp `(khách_chuẩn_hóa, mã_chuẩn_hóa)`. Kiểm tra `(customer, code) in self._used` và `.add(...)` đều là `O(1)` trung bình.
- **Vì sao cặp `(khách, mã)` phải là `tuple`?** Trong Python, mọi phần tử của `set` (hoặc khóa của `dict`) bắt buộc phải là đối tượng **bất biến (immutable) và băm được (hashable)** để giá trị băm không bị đổi sau khi đưa vào bảng băm. `tuple` chứa hai chuỗi `(str, str)` là bất biến nên băm được, còn `list` `[khách, mã]` có thể thay đổi phần tử nên không băm được (dùng `list` làm phần tử `set` sẽ văng `TypeError: unhashable type: 'list'`).

## 4. Thứ tự kiểm tra

Thứ tự bắt buộc trong `use`: `(1) mã có tồn tại -> (2) khách đã dùng mã này chưa -> (3) mã còn lượt không`.

- **Ảnh hưởng tới thông báo:**
  - Nếu mã không tồn tại thì báo ngay `"Mã không tồn tại: ..."` trước khi xét đã dùng hay hết lượt.
  - Nếu đổi thứ tự giữa **(2) "đã dùng"** và **(3) "hết lượt"**: xét trường hợp mã `A` có `1` lượt, `KH1` đã dùng hết lượt cuối đó (`_remaining['A'] == 0` và `('KH1', 'A') in _used`). Khi `KH1` bấm dùng lại `A`:
    - Theo đúng đặc tả (`đã dùng` trước `hết lượt`): hệ thống báo **`KH1 đã dùng mã A`** (nhấn mạnh đúng lý do từ chối với khách).
    - Nếu đảo ngược (`hết lượt` trước `đã dùng`): hệ thống sẽ báo **`Mã A đã hết lượt`**, làm sai thống kê nguyên nhân từ chối trên màn hình theo dõi.

## 5. Chi phí nếu dùng list

Nếu lưu danh sách khách đã dùng của mỗi mã bằng `list` thay vì `set`, với kịch bản **100.000 yêu cầu của 80.000 khách cho 1 mã 60.000 lượt**:
- Trong 60.000 yêu cầu hợp lệ đầu tiên (từ lượt 1 đến 60.000, vì `i % 80000` chưa trùng lặp), phép kiểm tra `customer in used_list` phải duyệt trung bình `0, 1, ..., 59.999` phần tử $\rightarrow$ tốn `59.999 * 60.000 / 2 ≈ 1,8 tỷ` phép so sánh.
- 40.000 yêu cầu còn lại: mỗi lần kiểm tra `customer in used_list` đều không thành công (hoặc trùng sau khi mã đã hết nếu kiểm tra đã dùng trước), duyệt tới `60.000` phần tử $\rightarrow$ thêm khoảng `2,4 tỷ` phép so sánh (hoặc tối thiểu `~1,2 tỷ` phép nếu tìm thấy ở nửa đầu).
- **Tổng cộng tốn khoảng 3 đến 4,2 tỷ phép so sánh** ($O(n^2)$), chạy mất hàng chục giây thay vì xong dưới 2 giây như dùng `set` ($O(1)$ mỗi lượt).

## 6. Kịch bản riêng và Bộ dữ liệu thử

**Kịch bản riêng:** 3 khách (`KH10`, `KH20`, `KH30`) cùng dùng mã `TET20` (2 lượt), xen kẽ `KH10` dùng lại:

| Lệnh | Dự đoán trước khi chạy | Kết quả chạy thật |
|---|---|---|
| `add_code("TET20", 2)` | `Đã thêm mã TET20 (2 lượt)` | `Đã thêm mã TET20 (2 lượt)` |
| `use("kh10", "tet20")` | `Áp dụng TET20 cho KH10 (còn 1 lượt)` | `Áp dụng TET20 cho KH10 (còn 1 lượt)` |
| `use("KH10 ", "TET20")` | `KH10 đã dùng mã TET20` | `KH10 đã dùng mã TET20` |
| `use("KH20", "TET20")` | `Áp dụng TET20 cho KH20 (còn 0 lượt)` | `Áp dụng TET20 cho KH20 (còn 0 lượt)` |
| `use("KH10", "TET20")` | `KH10 đã dùng mã TET20` | `KH10 đã dùng mã TET20` |
| `use("KH30", "TET20")` | `Mã TET20 đã hết lượt` | `Mã TET20 đã hết lượt` |

**Bộ dữ liệu thử phủ đủ 5 bẫy:**

| Đầu vào | Bẫy | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|
| `add_code(" xanh50", 9)` sau khi đã có `XANH50` (`2` lượt) | Bẫy 3, 4 | `"Mã đã tồn tại: XANH50"`, `remaining("XANH50") == 2` | `"Mã đã tồn tại: XANH50"`, `remaining == 2` |
| `add_code("SANBAY", 0)` | Bẫy 4 | `"Số lượt không hợp lệ: 0"`, `remaining("SANBAY") == -1` | `"Số lượt không hợp lệ: 0"`, `remaining == -1` |
| `use("kh001 ", "xanh50")` sau khi `KH001` đã dùng `XANH50` | Bẫy 1, 3 | `"KH001 đã dùng mã XANH50"`, không trừ lượt | `"KH001 đã dùng mã XANH50"`, không trừ lượt |
| `use("KH1", "A")` rồi `use("KH1", "B")` | Bẫy 1 (cùng khách khác mã) | Cả hai đều `"Áp dụng ..."` | Cả hai đều `"Áp dụng ..."` |
| `add_code("A", 1)` -> `use("KH1", "A")` -> `use("KH2", "A")` | Bẫy 2 (hết lượt) | `"Mã A đã hết lượt"`, `remaining("A") == 0` | `"Mã A đã hết lượt"`, `remaining == 0` |
| `add_code("TET", 60000)` + 100.000 lần `use` (80.000 khách) | Bẫy 5 (đợt Tết) | < 2 giây, `60.000` lần `"Áp dụng"`, `remaining("TET") == 0` | Đạt trong `test_100000_luot` (< 2 giây) |

## 7. Độ phức tạp

Gọi `m` là số mã khuyến mãi và `u` là tổng số lượt áp dụng thành công (`u <= n` với `n` là tổng số yêu cầu `use`):

| Hàm | Thời gian (trung bình) | Bộ nhớ phụ |
|---|---|---|
| `normalize` | `O(L)` với `L` là độ dài chuỗi (`O(1)` vì mã ngắn cố định) | `O(L)` |
| `add_code` | `O(1)` (tra khóa và chèn vào `dict` `_remaining`) | `O(m)` cho toàn bộ `_remaining` |
| `use` | `O(1)` (tra `dict` `_remaining`, tra `set` `_used`, trừ lượt và `add` tuple) | `O(u)` cho toàn bộ `_used` |
| `remaining` | `O(1)` (tra `dict` `_remaining`) | `O(1)` |
