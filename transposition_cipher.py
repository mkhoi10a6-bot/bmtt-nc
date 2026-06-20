"""Mã chuyển vị theo cột, hỗ trợ khóa có ký tự trùng và Unicode."""


def _order(key: str) -> list[int]:
    if not key:
        raise ValueError("Khóa không được để trống")
    return sorted(range(len(key)), key=lambda index: (key[index], index))


def encrypt(plaintext: str, key: str) -> str:
    """Ghi bản rõ theo hàng và đọc các cột theo thứ tự khóa."""
    if not plaintext:
        return ""
    width = len(key)
    order = _order(key)
    return "".join(plaintext[column::width] for column in order)


def decrypt(ciphertext: str, key: str) -> str:
    """Khôi phục bản rõ từ các cột không cần ký tự đệm."""
    if not ciphertext:
        return ""
    width = len(key)
    order = _order(key)
    full_rows, remainder = divmod(len(ciphertext), width)
    lengths = [full_rows + (1 if column < remainder else 0) for column in range(width)]
    columns = [""] * width
    cursor = 0
    for column in order:
        size = lengths[column]
        columns[column] = ciphertext[cursor:cursor + size]
        cursor += size
    return "".join(
        columns[column][row]
        for row in range(full_rows + (1 if remainder else 0))
        for column in range(width)
        if row < len(columns[column])
    )

