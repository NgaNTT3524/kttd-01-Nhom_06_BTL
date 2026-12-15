import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers import (
    TIMEOUT,
    mo_trang_dang_nhap,
    mo_trang_dang_ky,
    lay_cac_truong_dang_ky,
    dang_ky,
    kiem_tra_dang_ky_thanh_cong,
)

# Các ca kiểm thử đăng ký thất bại:
# (mô tả, tên, họ, email, username, password, confirm_password)
CAC_CA_DANG_KY_THAT_BAI = [
    ("REGFN02: Bỏ trống tất cả trường", "", "", "", "", "", ""),
    ("REGFN03: Bỏ trống tên", "", "Nguyen", "test01@gmail.com", "user_test01", "Showtime@123", "Showtime@123"),
    ("REGFN04: Bỏ trống họ", "An", "", "test02@gmail.com", "user_test02", "Showtime@123", "Showtime@123"),
    ("REGFN05: Bỏ trống email", "An", "Nguyen", "", "user_test03", "Showtime@123", "Showtime@123"),
    ("REGFN06: Bỏ trống username", "An", "Nguyen", "test04@gmail.com", "", "Showtime@123", "Showtime@123"),
    ("REGFN07: Bỏ trống password", "An", "Nguyen", "test05@gmail.com", "user_test05", "", ""),
    ("REGFN08: Bỏ trống xác nhận password", "An", "Nguyen", "test06@gmail.com", "user_test06", "Showtime@123", ""),
    ("REGFN09: Username đã tồn tại", "An", "Nguyen", "duplicate01@gmail.com", "login_valid01", "Maika304", "Showtime@123"),
    ("REGFN10: Email thiếu ký tự @", "An", "Nguyen", "testgmail.com", "user_test10", "Showtime@123", "Showtime@123"),
    ("REGFN11: Email thiếu tên miền", "An", "Nguyen", "test@", "user_test11", "Showtime@123", "Showtime@123"),
    ("REGFN12: Email chứa khoảng trắng", "An", "Nguyen", "test gmail@gmail.com", "user_test12", "Showtime@123", "Showtime@123"),
    ("REGFN13: Password không trùng khớp", "An", "Nguyen", "test13@gmail.com", "user_test13", "Showtime@123", "WrongPassword@123"),
    ("REGFN14: Email đã tồn tại", "An", "Nguyen", "test14@gmail.com", "user_test16", "Showtime@123", "Showtime@123"),
]


def kiem_tra_dang_ky_that_bai(driver):
    """Xác nhận vẫn ở lại form đăng ký và nút Logout không xuất hiện."""
    wait = WebDriverWait(driver, TIMEOUT)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//form")))
    assert len(lay_cac_truong_dang_ky(driver)) >= 6, "Không tìm thấy form đăng ký!"

    logout_hien_thi = [
        nut for nut in driver.find_elements(By.XPATH, "//*[normalize-space()='Logout']")
        if nut.is_displayed()
    ]
    assert not logout_hien_thi, "Đăng ký có dấu hiệu thành công ngoài ý muốn!"


def test_full_register(driver):
    """Kiểm thử toàn bộ các ca đăng ký không hợp lệ và đăng ký thành công."""
    mo_trang_dang_nhap(driver)
    mo_trang_dang_ky(driver)

    for mo_ta, ten, ho, email, username, password, confirm_password in CAC_CA_DANG_KY_THAT_BAI:
        dang_ky(driver, ten, ho, email, username, password, confirm_password)
        kiem_tra_dang_ky_that_bai(driver)
        print(f"PASS: {mo_ta}")

    # Tạo tài khoản mới theo timestamp để lần chạy lại không bị trùng dữ liệu
    suffix = int(time.time())
    dang_ky(
        driver,
        "An",
        "Nguyen",
        f"auto_{suffix}@gmail.com",
        f"user_{suffix}",
        "Showtime@123",
        "Showtime@123",
    )
    kiem_tra_dang_ky_thanh_cong(driver)


# Lệnh chạy:
# python -m pytest -v -s test_dangky.py
