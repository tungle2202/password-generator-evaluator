"""Sinh mật khẩu ngẫu nhiên và tính entropy lý thuyết (Chương 4, mục 4)."""

import math
import secrets
import string

MIN_LENGTH = 15
DEFAULT_LENGTH = 16

# Cấu hình C: bỏ 5 ký tự dễ nhầm O, 0, I, l, 1 khỏi cấu hình A (giữ lại chữ "o" thường).
AMBIGUOUS_CHARS = "O0Il1"

_CHARSET_A = string.ascii_uppercase + string.ascii_lowercase + string.digits + string.punctuation

CHARSETS: dict[str, str] = {
    "A": _CHARSET_A,
    "B": string.ascii_uppercase + string.ascii_lowercase + string.digits,
    "C": "".join(ch for ch in _CHARSET_A if ch not in AMBIGUOUS_CHARS),
}


def _validate(length: int, config: str) -> str:
    """Kiểm tra L và cấu hình; trả về tập ký tự tương ứng, sai thì báo ValueError."""
    if isinstance(length, bool) or not isinstance(length, int):
        raise ValueError(f"Độ dài L phải là số nguyên (nhận được: {length!r}).")
    if length < MIN_LENGTH:
        raise ValueError(f"Độ dài L phải >= {MIN_LENGTH} (nhận được: {length}).")
    if config not in CHARSETS:
        raise ValueError(f"Cấu hình phải là A, B hoặc C (nhận được: {config!r}).")
    return CHARSETS[config]


def generate_password(length: int = DEFAULT_LENGTH, config: str = "A") -> str:
    """Sinh mật khẩu dài `length`, mỗi ký tự chọn độc lập bằng secrets.choice."""
    charset = _validate(length, config)
    return "".join(secrets.choice(charset) for _ in range(length))


def calculate_entropy(length: int, config: str) -> float:
    """Tính entropy lý thuyết trước khi lọc: H = L * log2(N), đơn vị bit."""
    charset = _validate(length, config)
    return length * math.log2(len(charset))
