from helpers import truy_cap_website


def test_access(driver):
    """Kiểm tra truy cập thành công vào trang chủ Showtime."""
    truy_cap_website(driver)


# Lệnh chạy:
# python -m pytest -v -s test_access.py
