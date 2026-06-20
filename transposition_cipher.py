"""Mã chuyển vị theo cột dùng khóa số như giáo trình HUTECH."""


def validate_key(key: int) -> int:
    if not isinstance(key, int) or key < 2:
        raise ValueError("Khóa phải là số nguyên từ 2 trở lên")
    return key


def encrypt(plaintext: str, key: int) -> str:
    """Ghi bản rõ theo hàng có ``key`` cột rồi đọc lần lượt từng cột."""
    if not plaintext:
        return ""
    width = validate_key(key)
    return "".join(plaintext[column::width] for column in range(width))


def decrypt(ciphertext: str, key: int) -> str:
    """Khôi phục bản rõ từ các cột không cần ký tự đệm."""
    if not ciphertext:
        return ""
    width = validate_key(key)
    full_rows, remainder = divmod(len(ciphertext), width)
    lengths = [full_rows + (1 if column < remainder else 0) for column in range(width)]
    columns = [""] * width
    cursor = 0
    for column in range(width):
        size = lengths[column]
        columns[column] = ciphertext[cursor:cursor + size]
        cursor += size
    return "".join(
        columns[column][row]
        for row in range(full_rows + (1 if remainder else 0))
        for column in range(width)
        if row < len(columns[column])
    )
