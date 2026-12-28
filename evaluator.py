"""Đánh giá độ mạnh mật khẩu theo bộ quy tắc (Chương 4, mục 5)."""

import re
from pathlib import Path

MIN_LENGTH = 15
MIN_BLOCKLIST_SUBSTRING = 4
MIN_KEYBOARD_RUN = 4

WEAK, MEDIUM, STRONG = "Weak", "Medium", "Strong"

# Các hàng phím ngang; không xét ký hiệu, hàng dọc, đường chéo; không quay vòng.
KEYBOARD_ROWS = ("1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm")

# 4 chữ số liên tiếp trong khoảng 1900–2099, kể cả khi nằm trong dãy số dài hơn.
YEAR_PATTERN = re.compile(r"(?:19|20)\d\d")


def load_blocklist(path) -> set[str]:
    """Đọc blocklist: mỗi dòng một mục, đổi sang chữ thường, bỏ dòng trống và mục trùng."""
    text = Path(path).read_text(encoding="utf-8")
    return {line.strip().lower() for line in text.splitlines() if line.strip()}


def in_blocklist(lowered: str, blocklist: set[str]) -> bool:
    """Q trùng một mục của D, hoặc Q chứa một mục của D dài >= 4 ký tự."""
    if lowered in blocklist:
        return True
    return any(len(word) >= MIN_BLOCKLIST_SUBSTRING and word in lowered for word in blocklist)


def is_repeated(password: str) -> bool:
    """Toàn bộ chuỗi là một ký tự lặp lại (ví dụ aaaaaaaaaaaaaaa)."""
    return len(set(password)) == 1


def _step_up(a: str, b: str) -> bool:
    """b đứng ngay sau a theo mã ASCII; riêng chữ số quay vòng 9 -> 0."""
    return ord(b) - ord(a) == 1 or (a == "9" and b == "0")


def _step_down(a: str, b: str) -> bool:
    """b đứng ngay trước a theo mã ASCII; riêng chữ số quay vòng 0 -> 9."""
    return ord(a) - ord(b) == 1 or (a == "0" and b == "9")


def is_sequential(password: str) -> bool:
    """Mọi cặp ký tự liền kề đều tăng 1, hoặc đều giảm 1 (chữ cái không quay vòng)."""
    pairs = list(zip(password, password[1:]))
    if not pairs:
        return False
    return all(_step_up(a, b) for a, b in pairs) or all(_step_down(a, b) for a, b in pairs)


def has_keyboard_pattern(lowered: str) -> bool:
    """Q chứa >= 4 phím liền nhau trên cùng một hàng ngang, xuôi hoặc ngược."""
    for row in KEYBOARD_ROWS:
        for line in (row, row[::-1]):
            for i in range(len(line) - MIN_KEYBOARD_RUN + 1):
                if line[i:i + MIN_KEYBOARD_RUN] in lowered:
                    return True
    return False


def has_year_pattern(password: str) -> bool:
    """P chứa 4 chữ số liên tiếp tạo thành một năm trong khoảng 1900–2099."""
    return YEAR_PATTERN.search(password) is not None


def evaluate_password(password: str, blocklist: set[str]) -> tuple[str, str]:
    """Trả về (mức, lý do); kiểm tra đúng thứ tự, gặp vi phạm đầu tiên thì dừng."""
    lowered = password.lower()
    if len(password) < MIN_LENGTH:
        return WEAK, "độ dài dưới 15 ký tự"
    if in_blocklist(lowered, blocklist):
        return WEAK, "trùng hoặc chứa mục trong danh sách chặn"
    if is_repeated(password) or is_sequential(password):
        return WEAK, "chuỗi lặp hoặc tuần tự"
    if has_keyboard_pattern(lowered) or has_year_pattern(password):
        return MEDIUM, "chứa mẫu bàn phím hoặc năm"
    return STRONG, "không vi phạm quy tắc"
