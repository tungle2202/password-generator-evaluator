# Password Generator & Evaluator

Chương trình Python chạy trên Terminal: sinh mật khẩu ngẫu nhiên, kiểm định bằng bộ quy tắc và đề xuất 3 mật khẩu đạt mức Strong.

Bài tập nhóm môn Technical Writing and Presentation, Nhóm 6. Đề tài: *Design and Evaluation of a Password Generation and Strength Assessment Method*. Repo này là phần Chương 4 (Implementation).

## Yêu cầu

Python 3, chỉ dùng thư viện chuẩn (`secrets`, `string`, `math`, `re`, `pathlib`, `sys`; test dùng `unittest`).

## Chạy chương trình

```
python main.py
```

Nhập độ dài `L` (>= 15, bỏ trống = 16) và cấu hình tập ký tự:

| Cấu hình | Tập ký tự | N |
|---|---|---|
| A | Chữ hoa, chữ thường, chữ số, ký hiệu (không có dấu cách) | 94 |
| B | Chữ hoa, chữ thường, chữ số | 62 |
| C | Cấu hình A, bỏ `O 0 I l 1` | 89 |

## Chạy test

```
python -m unittest discover -v
```

## Cấu trúc

| File | Nhiệm vụ |
|---|---|
| `generator.py` | Tập ký tự A/B/C, sinh mật khẩu bằng `secrets.choice`, tính entropy `H = L * log2(N)` |
| `evaluator.py` | Đọc blocklist, đánh giá mật khẩu theo thứ tự quy tắc, trả về `(mức, lý do)` |
| `main.py` | Nhận đầu vào, sinh và đánh giá tới khi đủ 3 mật khẩu Strong (tối đa 100 lần thử) |
| `data/blocklist.txt` | Danh sách mật khẩu phổ biến dùng làm blocklist |
| `tests/` | Test cho từng module |

## Blocklist

| Mục | Giá trị |
|---|---|
| Tên | `10k-most-common.txt` |
| Nguồn | [SecLists](https://github.com/danielmiessler/SecLists) (Daniel Miessler và cộng sự), thư mục `Passwords/Common-Credentials/` |
| Phiên bản | commit `19ed1ea63c55901410703d6529ff35adc03b5247` |
| Link tải | https://raw.githubusercontent.com/danielmiessler/SecLists/19ed1ea63c55901410703d6529ff35adc03b5247/Passwords/Common-Credentials/10k-most-common.txt |
| Ngày tải | 2026-12-28 |
| SHA-256 | `68782d6a4a19a4768d5f15dd66bd534e7a33055cc755411e33f16d18c50fdcce` |
| Số dòng trong file | 10.001 |
| Số mục sau xử lý | 10.001 (đổi chữ thường, bỏ dòng trống và mục trùng; file gốc không có dòng trống hay mục trùng) |

File được giữ nguyên như bản tải về; việc chuẩn hóa do `load_blocklist` trong `evaluator.py` thực hiện khi chạy.
