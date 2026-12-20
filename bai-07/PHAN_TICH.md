# Phân tích lỗi: gom chuyến theo quận

## 1. Chạy tay kịch bản (mã hiện tại)

Trước vòng lặp, `groups = dict.fromkeys(["Ba Đình", "Cầu Giấy", "Hai Bà Trưng"], [])` trỏ cả ba khóa về **cùng một đối tượng `list`** `L0 = []`.

| Chuyến | Thao tác của mã cũ | `groups` sau chuyến |
|---|---|---|
| `("CX101", "Ba Đình")` | `"Ba Đình" in groups` -> `L0.append("CX101")` | `Ba Đình`, `Cầu Giấy`, `Hai Bà Trưng` cùng trỏ tới `['CX101']` |
| `("CX102", "Cầu Giấy")` | `"Cầu Giấy" in groups` -> `L0.append("CX102")` | Cả 3 quận cùng thành `['CX101', 'CX102']` |
| `("CX103", "Ba Đình")` | `"Ba Đình" in groups` -> `L0.append("CX103")` | Cả 3 quận cùng thành `['CX101', 'CX102', 'CX103']` |
| `("CX104", "Long Biên")` | Không có trong `groups` -> `groups["Khác"] = ["CX104"]` | 3 quận: `['CX101', 'CX102', 'CX103']`; `Khác`: `['CX104']` |
| `("CX105", "Cầu Giấy")` | `"Cầu Giấy" in groups` -> `L0.append("CX105")` | 3 quận: `['CX101', 'CX102', 'CX103', 'CX105']`; `Khác`: `['CX104']` |
| `("CX106", "Ba Đình")` | `"Ba Đình" in groups` -> `L0.append("CX106")` | 3 quận: `['CX101', 'CX102', 'CX103', 'CX105', 'CX106']`; `Khác`: `['CX104']` |
| `("CX107", "Gia Lâm")` | Không có trong `groups` -> `groups["Khác"] = ["CX107"]` (ghi đè!) | 3 quận: `['CX101', 'CX102', 'CX103', 'CX105', 'CX106']`; `Khác`: `['CX107']` |

**Kiểm chứng bằng `id(...)`:**
- Với `dict.fromkeys(["Ba Đình", "Cầu Giấy", "Hai Bà Trưng"], [])`, `len({id(v) for v in legacy.values()})` chỉ bằng **`1`** (cả 3 khóa có cùng một địa chỉ `id`, ví dụ cùng `1733755400064`). Sau khi chạy hết 7 chuyến, trong `groups` chỉ có **2 đối tượng `list` khác nhau**: 1 `list` dùng chung cho cả 3 quận theo dõi và 1 `list` của khóa `"Khác"`.
- Sau khi sửa bằng `{district: [] for district in districts}`, `len({id(v) for v in fixed.values()})` bằng **`3`** (mỗi quận có `list` riêng biệt).

## 2. Vì sao các quận dùng chung list

Trong Python, biểu thức `[]` được đánh giá **một lần duy nhất** trước khi truyền làm đối số mặc định cho `dict.fromkeys(districts, [])`. Phương thức `fromkeys` chỉ gán cùng tham chiếu tới đối tượng `list` duy nhất đó cho mọi khóa, nên khi gọi `.append(...)` qua bất kỳ quận nào thì tất cả quận còn lại đều thay đổi theo.

Cách sửa khởi tạo để mỗi quận có một `list` độc lập:

```python
groups = {district: [] for district in districts}
```

## 3. Lỗi của khóa "Khác"

- Dòng gây lỗi: `groups["Khác"] = [code]`. Mỗi khi gặp một chuyến ở quận ngoài danh sách, lệnh này tạo list mới `[code]` và **ghi đè mất** toàn bộ các chuyến `"Khác"` trước đó, nên cuối cùng chỉ còn chuyến cuối (`"CX107"`).
- Hai cách sửa:
  - Dùng `setdefault`: `groups.setdefault("Khác", []).append(code)`
  - Dùng `if`: `if "Khác" not in groups: groups["Khác"] = []` rồi `groups["Khác"].append(code)`
- **Độ phức tạp:** cả hai cách đều tra bảng băm `dict` mất `O(1)` trung bình rồi `.append()` mất `O(1)` khấu hao, nên có **cùng độ phức tạp** (`O(1)` cho mỗi chuyến, `O(k + n)` cho toàn hàm).

## 4. max(groups, key=len) so sánh gì

- Khi duyệt một `dict`, `max(groups, key=len)` duyệt qua các **khóa** (chuỗi tên quận) và gọi `len(tên_quận)`, tức đang so sánh **độ dài tên quận** chứ không phải số chuyến `len(groups[tên_quận])`.
- Trên kịch bản mẫu: `"Hai Bà Trưng"` có `12` ký tự (`> "Cầu Giấy"` `8` > `"Ba Đình"` `7` > `"Khác"` `4`), nên dù không có chuyến nào vẫn bị chọn làm quận "đông nhất".

Viết lại `busiest` bằng một vòng lặp:

```python
def busiest(groups):
    if not groups:
        return None
    best_district = None
    best_count = -1
    for district, trip_codes in groups.items():
        if len(trip_codes) > best_count:
            best_count = len(trip_codes)
            best_district = district
    return best_district
```

## 5. Quy tắc khi bằng nhau

- Nếu đổi `>` thành `>=`, khi có hai quận cùng số chuyến nhiều nhất, `best_district` sẽ bị ghi đè nên hệ thống chọn **quận đứng sau** thay vì quận đứng trước.
- Đặc tả cần quy định rõ ràng cho trường hợp bằng nhau để hành vi hệ thống luôn nhất quán (deterministic), giúp trưởng ca biết chính xác ưu tiên điều xe dự phòng theo thứ tự danh sách theo dõi và đảm bảo kết quả kiểm thử tự động luôn thống nhất.

## 6. Độ phức tạp

Với `n` chuyến trong `trips` và `k` quận trong `districts`:
- Khởi tạo `groups = {district: [] for district in districts}` tốn **`O(k)`**.
- Duyệt `n` chuyến, mỗi chuyến kiểm tra `district in groups` và `.append(code)` tốn **`O(1)`** trung bình $\rightarrow$ cả vòng lặp tốn **`O(n)`**.
- Tổng độ phức tạp của `group_by_district`: **`O(k + n)`** thời gian và **`O(k + n)`** bộ nhớ.
- **Vì sao dùng `district in groups` thay vì `district in districts`?**
  - `groups` là `dict` (bảng băm) nên `district in groups` tra cứu trong **`O(1)`** trung bình.
  - `districts` là `list` nên `district in districts` phải duyệt tuần tự từ đầu tới khi thấy, tốn **`O(k)`** cho mỗi chuyến — lặp trên `n` chuyến sẽ đẩy thời gian thành **`O(n · k)`**, chậm đi đáng kể khi có hàng chục nghìn chuyến.

## 7. Thứ tự khóa

- Từ Python 3.7 trở lên, `dict` bảo toàn **thứ tự chèn khóa**.
- Vì toàn bộ `k` quận trong `districts` được chèn vào `groups` ngay ở bước khởi tạo, mọi khóa đó đều đứng trước theo đúng thứ tự của `districts`. Khóa `"Khác"` chỉ được tạo (lần đầu tiên bằng `setdefault`) trong vòng lặp `for` phía sau, nên **`"Khác"` luôn tự động nằm ở cuối `dict` mà không cần sắp xếp lại** (và nếu không có chuyến nào ngoài danh sách thì `"Khác"` không xuất hiện).

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Không có chuyến: `group_by_district([], ["Ba Đình", "Cầu Giấy", "Hai Bà Trưng"])` | `{'Ba Đình': [], 'Cầu Giấy': [], 'Hai Bà Trưng': []}`; `busiest` trả `'Ba Đình'` | `{'Ba Đình': [], 'Cầu Giấy': [], 'Hai Bà Trưng': []}`; `busiest` trả `'Ba Đình'` |
| Mọi chuyến ngoài danh sách: `[("CX1", "Long Biên"), ("CX2", "Đông Anh")]`, `["Ba Đình"]` | `{'Ba Đình': [], 'Khác': ['CX1', 'CX2']}` | `{'Ba Đình': [], 'Khác': ['CX1', 'CX2']}` |
| Danh sách quận rỗng: `[("CX1", "Long Biên")]`, `[]` (và `busiest({})`) | `{'Khác': ['CX1']}`; `busiest({})` trả `None` | `{'Khác': ['CX1']}`; `busiest({})` trả `None` |
| Hai quận bằng số chuyến: `[("CX1", "Ba Đình"), ("CX2", "Cầu Giấy")]`, `["Ba Đình", "Cầu Giấy"]` | `busiest` trả `'Ba Đình'` (quận đứng trước) | `busiest` trả `'Ba Đình'` |
| Quận tên dài nhất nhưng ít chuyến nhất: `[("CX1", "Ba Đình"), ("CX2", "Ba Đình"), ("CX3", "Hai Bà Trưng")]`, `["Hai Bà Trưng", "Ba Đình"]` | `busiest` trả `'Ba Đình'` (2 chuyến > 1 chuyến) | `busiest` trả `'Ba Đình'` |
