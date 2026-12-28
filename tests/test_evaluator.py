"""Kiểm thử evaluator.py theo bảng chuỗi mẫu (CONTEXT.md mục 8)."""

import tempfile
import unittest
from pathlib import Path

from evaluator import (
    evaluate_password,
    has_keyboard_pattern,
    has_year_pattern,
    is_sequential,
    load_blocklist,
)

TEST_BLOCKLIST = {"password", "qwerty"}

# (chuỗi, mức kỳ vọng, lý do kỳ vọng) — đúng bảng chuỗi mẫu.
SAMPLES = [
    ("Kv7#tR!mZ2&xLp", "Weak", "độ dài dưới 15 ký tự"),
    ("Xk9#PassWord!mQ7z", "Weak", "trùng hoặc chứa mục trong danh sách chặn"),
    ("Kv7#qwertyXm2&Lp", "Weak", "trùng hoặc chứa mục trong danh sách chặn"),
    ("aaaaaaaaaaaaaaa", "Weak", "chuỗi lặp hoặc tuần tự"),
    ("abcdefghijklmno", "Weak", "chuỗi lặp hoặc tuần tự"),
    ("123456789012345", "Weak", "chuỗi lặp hoặc tuần tự"),
    ("543210987654321", "Weak", "chuỗi lặp hoặc tuần tự"),
    ("Kv7#ytrewXm2&Lp9", "Medium", "chứa mẫu bàn phím hoặc năm"),
    ("Kv#520247$XmRtLp", "Medium", "chứa mẫu bàn phím hoặc năm"),
    ("nopqrstuvwxyzabc", "Strong", "không vi phạm quy tắc"),
    ("abcabcabcabcabc", "Strong", "không vi phạm quy tắc"),
    ("Kv7#tR!mZ2&xLp9Q", "Strong", "không vi phạm quy tắc"),
]


class TestSampleTable(unittest.TestCase):
    def test_samples(self):
        """Mọi chuỗi mẫu cho đúng mức và lý do với blocklist test."""
        for password, level, reason in SAMPLES:
            with self.subTest(password=password):
                self.assertEqual(evaluate_password(password, TEST_BLOCKLIST), (level, reason))

    def test_qwerty_empty_blocklist_is_medium(self):
        """Blocklist rỗng: Kv7#qwertyXm2&Lp là Medium (mẫu bàn phím)."""
        self.assertEqual(evaluate_password("Kv7#qwertyXm2&Lp", set())[0], "Medium")


class TestRuleDetails(unittest.TestCase):
    def test_short_blocklist_entry_exact_match_only(self):
        """Mục dài < 4 ký tự chỉ tính khi trùng toàn bộ, không tính khi là chuỗi con."""
        self.assertEqual(evaluate_password("Kv7#abcXm2&Lp9Qz", {"abc"})[0], "Strong")

    def test_blocklist_exact_match(self):
        """Q trùng toàn bộ một mục của D thì Weak."""
        self.assertEqual(evaluate_password("Kv7#tR!mZ2&xLp9Q", {"kv7#tr!mz2&xlp9q"})[0], "Weak")

    def test_sequential(self):
        """Tuần tự: chữ số quay vòng, chữ cái không quay vòng."""
        self.assertTrue(is_sequential("onmlkjihgfedcba"))
        self.assertTrue(is_sequential("890123"))
        self.assertTrue(is_sequential("210987"))
        self.assertFalse(is_sequential("xyzab"))
        self.assertFalse(is_sequential("cbazy"))

    def test_keyboard(self):
        """Mẫu bàn phím: >= 4 phím trên một hàng, xuôi/ngược; hàng không quay vòng."""
        self.assertTrue(has_keyboard_pattern("xxasdfxx"))
        self.assertTrue(has_keyboard_pattern("xxmnbvxx"))
        self.assertFalse(has_keyboard_pattern("xxasdxx"))
        self.assertFalse(has_keyboard_pattern("xxopqwxx"))   # không quay vòng
        self.assertFalse(has_keyboard_pattern("xxqazwsxx"))  # hàng dọc/chéo không tính

    def test_year(self):
        """Mẫu năm: 1900–2099, kể cả trong dãy số dài hơn."""
        self.assertTrue(has_year_pattern("x1900x"))
        self.assertTrue(has_year_pattern("x2099x"))
        self.assertTrue(has_year_pattern("520247"))
        self.assertFalse(has_year_pattern("x1899x"))
        self.assertFalse(has_year_pattern("x2100x"))


class TestLoadBlocklist(unittest.TestCase):
    def test_lowercase_dedupe_skip_blank(self):
        """Đổi chữ thường, bỏ dòng trống và mục trùng."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "list.txt"
            path.write_text("Password\n\npassword\n  QWERTY  \n\n123456\n", encoding="utf-8")
            self.assertEqual(load_blocklist(path), {"password", "qwerty", "123456"})


if __name__ == "__main__":
    unittest.main()
