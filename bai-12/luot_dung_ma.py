"""Sổ lượt dùng mã khuyến mãi Xanh SM: mỗi mã có số lượt tối đa, mỗi khách chỉ dùng một mã một lần."""


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, chữ in hoa."""
    return text.strip().upper()


class PromoBook:
    def __init__(self):
        # dict lưu số lượt còn lại theo mã -> tra cứu và trừ lượt O(1) trung bình
        self._remaining = {}
        # set lưu tuple (khách, mã) -> kiểm tra khách đã dùng mã chưa trong O(1) trung bình
        self._used = set()

    def add_code(self, code, max_uses):
        """Thêm mã với số lượt tối đa; trả dòng thông báo."""
        clean_code = normalize(code)
        if clean_code in self._remaining:
            return f"Mã đã tồn tại: {clean_code}"
        if isinstance(max_uses, bool) or not isinstance(max_uses, int) or max_uses < 1:
            return f"Số lượt không hợp lệ: {max_uses}"
        self._remaining[clean_code] = max_uses
        return f"Đã thêm mã {clean_code} ({max_uses} lượt)"

    def use(self, customer, code):
        """Khách dùng mã; trả dòng thông báo. Chỉ trừ lượt khi áp dụng thành công."""
        clean_customer = normalize(customer)
        clean_code = normalize(code)

        # Kiểm tra đúng thứ tự: tồn tại -> khách đã dùng -> còn lượt
        if clean_code not in self._remaining:
            return f"Mã không tồn tại: {clean_code}"
        if (clean_customer, clean_code) in self._used:
            return f"{clean_customer} đã dùng mã {clean_code}"
        if self._remaining[clean_code] <= 0:
            return f"Mã {clean_code} đã hết lượt"

        self._remaining[clean_code] -= 1
        self._used.add((clean_customer, clean_code))
        return f"Áp dụng {clean_code} cho {clean_customer} (còn {self._remaining[clean_code]} lượt)"

    def remaining(self, code):
        """Số lượt còn lại của mã; mã không có thì trả -1."""
        return self._remaining.get(normalize(code), -1)


if __name__ == "__main__":
    book = PromoBook()
    print(book.add_code("XANH50", 2))
    print(book.add_code("xanh50 ", 5))
    print(book.add_code("SANBAY", 0))
    print(book.use("KH001", "XANH50"))
    print(book.use("kh001", " xanh50"))
    print(book.use("KH002", "XANH50"))
    print(book.use("KH003", "XANH50"))
    print(book.use("KH003", "TET2026"))
    print("Còn lại:", book.remaining("XANH50"), book.remaining("TET2026"))
