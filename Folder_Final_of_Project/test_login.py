import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from helpers import (
    USERNAME,
    PASSWORD,
    mo_trang_dang_nhap,
    nhap_thong_tin,
    nhan_nut_dang_nhap,
    dang_nhap,
    dang_xuat,
    kiem_tra_dang_xuat_thanh_cong,
)

# Danh sách các ca đăng nhập thất bại: (mô tả, username, password)
CAC_CA_DANG_NHAP_THAT_BAI = [
    ("Bỏ trống tất cả thông tin", "", ""),
    ("Bỏ trống Username", "", "Showtime@123"),
    ("Bỏ trống Password", "login_valid01", ""),
    ("Username không tồn tại", "username_khong_ton_tai_123", "Showtime@123"),
    ("Password sai", USERNAME, "PasswordSai123"),
]


def kiem_tra_dang_nhap_that_bai(driver, username, password):
    """Kiểm tra đăng nhập với thông tin không hợp lệ (kỳ vọng bị chặn, không thấy Logout)."""
    nhap_thong_tin(driver, username, password)
    nhan_nut_dang_nhap(driver)

    try:
        WebDriverWait(driver, 3).until(
            EC.visibility_of_element_located((By.XPATH, "//*[normalize-space()='Logout']"))
        )
        pytest.fail("PHÁT HIỆN LỖI: Đăng nhập thành công dù thông tin không hợp lệ!")
    except TimeoutException:
        pass

    login_button = WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((By.XPATH, "//button[contains(., 'Einloggen')]"))
    )
    assert login_button.is_displayed(), "Giao diện đăng nhập không còn hiển thị!"


def test_full_login(driver):
    """Kiểm thử toàn bộ chức năng đăng nhập (các ca lỗi, đăng nhập hợp lệ và đăng xuất)."""
    mo_trang_dang_nhap(driver)

    for mo_ta, username, password in CAC_CA_DANG_NHAP_THAT_BAI:
        kiem_tra_dang_nhap_that_bai(driver, username, password)
        print(f"PASS: {mo_ta}")

    dang_nhap(driver, USERNAME, PASSWORD)
    print("PASS: Đăng nhập với tài khoản hợp lệ")

    dang_xuat(driver)
    kiem_tra_dang_xuat_thanh_cong(driver)


# Lệnh chạy:
# python -m pytest -v -s test_login.py
