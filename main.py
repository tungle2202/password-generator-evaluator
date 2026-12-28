"""Chương trình Terminal: sinh mật khẩu, kiểm định và đề xuất 3 mật khẩu Strong (mục 6)."""

import sys
from pathlib import Path

from evaluator import STRONG, evaluate_password, load_blocklist
from generator import CHARSETS, DEFAULT_LENGTH, MIN_LENGTH, calculate_entropy, generate_password

BLOCKLIST_PATH = Path(__file__).parent / "data" / "blocklist.txt"
MAX_ATTEMPTS = 100
TARGET = 3


def parse_length(text: str) -> int:
    """Đổi chuỗi nhập thành L; bỏ trống = 16; sai kiểu hoặc L < 15 thì ValueError."""
    text = text.strip()
    if text == "":
        return DEFAULT_LENGTH
    try:
        length = int(text)
    except ValueError:
        raise ValueError(f"Độ dài L phải là số nguyên (nhận được: {text!r}).") from None
    if length < MIN_LENGTH:
        raise ValueError(f"Độ dài L phải >= {MIN_LENGTH} (nhận được: {length}).")
    return length


def parse_config(text: str) -> str:
    """Đổi chuỗi nhập thành cấu hình A, B hoặc C (không phân biệt hoa thường)."""
    config = text.strip().upper()
    if config not in CHARSETS:
        raise ValueError(f"Cấu hình phải là A, B hoặc C (nhận được: {text.strip()!r}).")
    return config


def find_strong_passwords(length, config, evaluate, max_attempts=MAX_ATTEMPTS, target=TARGET):
    """Sinh và đánh giá tới khi đủ `target` mật khẩu Strong hoặc hết `max_attempts` lần.

    `evaluate` nhận P, trả về (mức, lý do). Trả về (danh sách mật khẩu Strong, số lần thử k).
    """
    r = []
    k = 0
    while len(r) < target and k < max_attempts:
        k += 1
        password = generate_password(length, config)
        level, _reason = evaluate(password)
        if level == STRONG:
            r.append(password)
    return r, k


def run(length_text: str, config_text: str, evaluate) -> int:
    """Chạy luồng chính với đầu vào dạng chuỗi; in kết quả; trả về mã thoát (0 = thành công)."""
    try:
        length = parse_length(length_text)
        config = parse_config(config_text)
    except ValueError as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 1

    passwords, attempts = find_strong_passwords(length, config, evaluate)
    if len(passwords) < TARGET:
        print(
            f"Lỗi: sau {attempts} lần thử chỉ tìm được {len(passwords)}/{TARGET} mật khẩu Strong.",
            file=sys.stderr,
        )
        return 1

    print(f"3 mật khẩu Strong (L = {length}, cấu hình {config}):")
    for i, password in enumerate(passwords, 1):
        print(f"  {i}. {password}")
    print(f"Entropy lý thuyết H = {calculate_entropy(length, config):.2f} bit")
    print(f"Số lần thử k = {attempts}")
    return 0


def main() -> int:
    """Đọc blocklist, hỏi L và cấu hình từ Terminal, rồi chạy luồng chính."""
    try:
        blocklist = load_blocklist(BLOCKLIST_PATH)
    except OSError as exc:
        print(f"Lỗi: không đọc được blocklist {BLOCKLIST_PATH} ({exc.strerror}).", file=sys.stderr)
        return 1

    try:
        length_text = input(f"Nhập độ dài L (>= {MIN_LENGTH}, bỏ trống = {DEFAULT_LENGTH}): ")
        config_text = input("Chọn cấu hình (A, B, C): ")
    except (EOFError, KeyboardInterrupt):
        print("\nĐã hủy.", file=sys.stderr)
        return 1

    return run(length_text, config_text, lambda p: evaluate_password(p, blocklist))


if __name__ == "__main__":
    sys.exit(main())
