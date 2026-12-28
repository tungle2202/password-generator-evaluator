"""Kiểm thử generator.py: kích thước tập ký tự, L = 14, cấu hình sai, entropy."""

import string
import unittest

from generator import CHARSETS, calculate_entropy, generate_password


class TestCharsets(unittest.TestCase):
    def test_sizes(self):
        """Ba tập ký tự có đúng 94, 62, 89 ký tự."""
        self.assertEqual(len(CHARSETS["A"]), 94)
        self.assertEqual(len(CHARSETS["B"]), 62)
        self.assertEqual(len(CHARSETS["C"]), 89)

    def test_no_duplicates_or_space(self):
        """Không có ký tự trùng và không có dấu cách."""
        for config, charset in CHARSETS.items():
            self.assertEqual(len(set(charset)), len(charset), config)
            self.assertNotIn(" ", charset, config)

    def test_config_c_excludes_ambiguous_keeps_lowercase_o(self):
        """C bỏ O, 0, I, l, 1 nhưng giữ chữ o thường."""
        for ch in "O0Il1":
            self.assertNotIn(ch, CHARSETS["C"])
        self.assertIn("o", CHARSETS["C"])
        self.assertEqual(set(CHARSETS["A"]) - set(CHARSETS["C"]), set("O0Il1"))

    def test_config_b_alphanumeric(self):
        """B chỉ gồm chữ và số."""
        self.assertTrue(CHARSETS["B"].isalnum())


class TestGeneratePassword(unittest.TestCase):
    def test_length_and_charset(self):
        """Mật khẩu đúng độ dài và chỉ dùng ký tự của cấu hình."""
        for config in "ABC":
            for length in (15, 16, 20):
                p = generate_password(length, config)
                self.assertEqual(len(p), length)
                self.assertTrue(set(p) <= set(CHARSETS[config]))

    def test_default_length_16(self):
        """Mặc định L = 16."""
        self.assertEqual(len(generate_password()), 16)

    def test_reject_length_14(self):
        """TC-01: L = 14 bị từ chối, thông báo yêu cầu L >= 15."""
        with self.assertRaises(ValueError) as ctx:
            generate_password(14, "A")
        self.assertIn(">= 15", str(ctx.exception))

    def test_reject_non_integer_length(self):
        """L không phải số nguyên bị từ chối."""
        for bad in (15.0, "16", None, True):
            with self.assertRaises(ValueError):
                generate_password(bad, "A")

    def test_reject_bad_config(self):
        """Cấu hình khác A, B, C bị từ chối."""
        for bad in ("D", "a", "", None):
            with self.assertRaises(ValueError):
                generate_password(16, bad)


class TestEntropy(unittest.TestCase):
    def test_values_l16(self):
        """H với L = 16 khớp bảng mục 4."""
        self.assertAlmostEqual(calculate_entropy(16, "A"), 104.87, places=2)
        self.assertAlmostEqual(calculate_entropy(16, "B"), 95.27, places=2)
        self.assertAlmostEqual(calculate_entropy(16, "C"), 103.61, places=2)

    def test_entropy_rejects_invalid(self):
        """calculate_entropy cũng từ chối L < 15 và cấu hình sai."""
        with self.assertRaises(ValueError):
            calculate_entropy(14, "A")
        with self.assertRaises(ValueError):
            calculate_entropy(16, "X")


if __name__ == "__main__":
    unittest.main()
