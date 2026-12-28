"""Kiểm thử main.py: vòng lặp tìm mật khẩu Strong, TC-06 và xử lý đầu vào."""

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from main import find_strong_passwords, parse_config, parse_length, run


def always_weak(password):
    """Bộ đánh giá giả: luôn trả về Weak."""
    return "Weak", "giả lập"


def always_strong(password):
    """Bộ đánh giá giả: luôn trả về Strong."""
    return "Strong", "giả lập"


class CountingEvaluator:
    """Bộ đánh giá giả luôn Weak, đếm số lần được gọi."""

    def __init__(self):
        self.calls = 0

    def __call__(self, password):
        self.calls += 1
        return "Weak", "giả lập"


def capture_run(length_text, config_text, evaluate):
    """Gọi run và trả về (mã thoát, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = run(length_text, config_text, evaluate)
    return code, out.getvalue(), err.getvalue()


class TestFindStrongPasswords(unittest.TestCase):
    def test_tc06_stops_after_exactly_100(self):
        """TC-06: bộ đánh giá luôn Weak -> dừng sau đúng 100 lần, không có mật khẩu."""
        fake = CountingEvaluator()
        passwords, attempts = find_strong_passwords(16, "A", fake)
        self.assertEqual(passwords, [])
        self.assertEqual(attempts, 100)
        self.assertEqual(fake.calls, 100)

    def test_stops_when_target_reached(self):
        """Đủ 3 mật khẩu Strong thì dừng ngay, k = 3."""
        passwords, attempts = find_strong_passwords(16, "B", always_strong)
        self.assertEqual(len(passwords), 3)
        self.assertEqual(attempts, 3)
        for p in passwords:
            self.assertEqual(len(p), 16)
            self.assertTrue(p.isalnum())

    def test_only_strong_kept(self):
        """Chỉ giữ mật khẩu Strong; k đếm mọi lần thử."""
        results = iter(["Weak", "Strong", "Medium", "Strong", "Weak", "Strong"])
        passwords, attempts = find_strong_passwords(16, "A", lambda p: (next(results), ""))
        self.assertEqual(len(passwords), 3)
        self.assertEqual(attempts, 6)


class TestRun(unittest.TestCase):
    def test_tc06_reports_error(self):
        """TC-06: run báo lỗi và trả về mã khác 0."""
        code, out, err = capture_run("16", "A", always_weak)
        self.assertEqual(code, 1)
        self.assertIn("100 lần thử", err)
        self.assertEqual(out, "")

    def test_tc01_length_14_rejected(self):
        """TC-01: L = 14 bị từ chối, thông báo yêu cầu L >= 15."""
        code, out, err = capture_run("14", "A", always_strong)
        self.assertEqual(code, 1)
        self.assertIn(">= 15", err)

    def test_success_output(self):
        """Thành công: in 3 mật khẩu, H và k."""
        code, out, err = capture_run("", "a", always_strong)
        self.assertEqual(code, 0)
        self.assertIn("H = 104.87", out)
        self.assertIn("k = 3", out)
        self.assertEqual(err, "")


class TestParsing(unittest.TestCase):
    def test_length(self):
        """Bỏ trống = 16; số hợp lệ được nhận."""
        self.assertEqual(parse_length(""), 16)
        self.assertEqual(parse_length("  20 "), 20)

    def test_length_invalid(self):
        """Sai kiểu hoặc L < 15 -> ValueError."""
        for bad in ("14", "abc", "15.5", "-16"):
            with self.assertRaises(ValueError):
                parse_length(bad)

    def test_config(self):
        """Cấu hình A/B/C nhận cả chữ thường; giá trị khác -> ValueError."""
        self.assertEqual(parse_config(" c "), "C")
        for bad in ("", "D", "AB"):
            with self.assertRaises(ValueError):
                parse_config(bad)


if __name__ == "__main__":
    unittest.main()
