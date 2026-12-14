import os
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers import (
    BASE_URL,
    USERNAME,
    TIMEOUT,
    cho_trang_tai,
    thuc_hien_dang_nhap,
    mo_trang_dang_nhap,
    dang_nhap,
    dieu_huong_navbar,
    _xoa_o_nhap,
)


def _mo_dashboard(driver):
    """Điều hướng từ navbar sang trang Dashboard và chờ hiển thị."""
    dieu_huong_navbar(driver, "Dashboard", "Bảng điều khiển")
    wait = WebDriverWait(driver, TIMEOUT)
    wait.until(lambda d: "/dashboard" in d.current_url)
    wait.until(
        EC.visibility_of_element_located((By.XPATH, "//h1[normalize-space()='Dashboard']"))
    )


def test_quan_tri_dashboard_va_dieu_huong(driver):
    """Kiểm tra trang Dashboard và điều hướng tới Meine Tickets / Account bearbeiten."""
    thuc_hien_dang_nhap(driver)
    _mo_dashboard(driver)

    wait = WebDriverWait(driver, TIMEOUT)
    loi_chao = wait.until(
        EC.visibility_of_element_located((By.XPATH, "//h4[contains(., 'Willkommen')]"))
    )
    assert loi_chao.is_displayed(), "Không hiển thị lời chào người dùng trên Dashboard!"

    muc_ve = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//div[contains(@class, 'DashboardListItem')][.//h3[contains(., 'Meine Tickets')]]")
        )
    )
    muc_tai_khoan = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//div[contains(@class, 'DashboardListItem')][.//h3[contains(., 'Account bearbeiten')]]")
        )
    )
    assert muc_ve.is_displayed() and muc_tai_khoan.is_displayed()

    # Điều hướng sang Account bearbeiten
    muc_tai_khoan.click()
    wait.until(lambda d: "/user/account" in d.current_url)
    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//h1[normalize-space()='Account bearbeiten']")
        )
    )

    # Quay lại Dashboard và điều hướng sang Meine Tickets
    _mo_dashboard(driver)
    wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//div[contains(@class, 'DashboardListItem')][.//h3[contains(., 'Meine Tickets')]]")
        )
    ).click()
    wait.until(lambda d: "/user/tickets" in d.current_url)


def test_quan_tri_tai_khoan_va_kiem_tra_mat_khau_khong_khop(driver):
    """Kiểm tra thông tin tài khoản trên /user/account và validate mật khẩu xác nhận."""
    thuc_hien_dang_nhap(driver)
    _mo_dashboard(driver)

    wait = WebDriverWait(driver, TIMEOUT)
    wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//*[contains(text(), 'Account bearbeiten')]")
        )
    ).click()
    wait.until(lambda d: "/user/account" in d.current_url)

    ten = wait.until(EC.visibility_of_element_located((By.ID, "firstName"))).get_attribute("value")
    ho = driver.find_element(By.ID, "lastName").get_attribute("value")
    email = driver.find_element(By.ID, "eMail").get_attribute("value")
    ten_dn = driver.find_element(By.ID, "username").get_attribute("value")

    assert ten and ho and email, "Thông tin hồ sơ tài khoản không được tải đầy đủ!"
    assert ten_dn == USERNAME, f"Username hiển thị '{ten_dn}' không khớp '{USERNAME}'!"

    # Nhập 2 mật khẩu mới không trùng khớp -> hệ thống báo lỗi, không cho lưu
    o_mk = driver.find_element(By.ID, "password")
    o_mk_lap = driver.find_element(By.ID, "passwordRepeat")
    _xoa_o_nhap(o_mk)
    o_mk.send_keys("MatKhauMoi@123")
    _xoa_o_nhap(o_mk_lap)
    o_mk_lap.send_keys("KhacNhau@456")

    driver.find_element(
        By.XPATH, "//button[contains(., 'Änderungen speichern')]"
    ).click()

    loi = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(., 'Passwörter stimmen nicht überein')]")
        )
    )
    assert loi.is_displayed(), "Không hiển thị lỗi mật khẩu nhập lại không khớp!"
    assert "/user/account" in driver.current_url


def test_quan_tri_phan_quyen_chan_truy_cap(driver):
    """Kiểm tra phân quyền: chặn khách chưa đăng nhập và chặn user thường vào các route /admin/*."""
    wait = WebDriverWait(driver, TIMEOUT)

    # 1. Chưa đăng nhập truy cập các trang quản trị -> đều bị điều hướng về /login
    for route in ("/dashboard", "/user/account", "/admin/movies", "/tickets/validation"):
        driver.get(f"{BASE_URL}{route}")
        wait.until(lambda d: "/login" in d.current_url)
        assert "/login" in driver.current_url, (
            f"Route bảo vệ {route} không chuyển về /login khi chưa đăng nhập!"
        )

    # 2. Đăng nhập bằng tài khoản USER thường -> không thấy menu Admin và bị chặn khi vào /admin/*
    thuc_hien_dang_nhap(driver)
    _mo_dashboard(driver)

    noi_dung_dash = driver.find_element(By.TAG_NAME, "body").text
    for muc_admin in (
        "Film-Verwaltung",
        "Kinosaal-Verwaltung",
        "Sitzplatz-Verwaltung",
        "Vorführung-Verwaltung",
        "Mitarbeiter-Verwaltung",
        "Ticket Scanner",
    ):
        assert muc_admin not in noi_dung_dash, (
            f"Tài khoản USER thường không được phép thấy mục '{muc_admin}'!"
        )

    for admin_route in (
        "/admin/movies",
        "/admin/cinemas",
        "/admin/seattypes",
        "/admin/screenings/edit",
        "/admin/staff",
        "/tickets/validation",
    ):
        driver.execute_script(
            "window.history.pushState({}, '', arguments[0]); "
            "window.dispatchEvent(new PopStateEvent('popstate'));",
            admin_route,
        )
        cho_trang_tai(driver)
        wait.until(lambda d: admin_route not in d.current_url)
        assert admin_route not in driver.current_url, (
            f"Tài khoản USER vẫn truy cập được vào route quản trị {admin_route}!"
        )


def test_quan_tri_admin_toan_quyen(driver):
    """Kiểm tra đầy đủ các trang quản trị /admin/* nếu có biến môi trường ADMIN_USERNAME & ADMIN_PASSWORD."""
    admin_user = os.environ.get("ADMIN_USERNAME")
    admin_pass = os.environ.get("ADMIN_PASSWORD")
    if not admin_user or not admin_pass:
        pytest.skip(
            "Bỏ qua test quyền Admin: chưa cấu hình biến môi trường ADMIN_USERNAME / ADMIN_PASSWORD."
        )

    mo_trang_dang_nhap(driver)
    dang_nhap(driver, admin_user, admin_pass)
    _mo_dashboard(driver)

    wait = WebDriverWait(driver, TIMEOUT)
    cac_muc_admin = [
        ("Film-Verwaltung", "/admin/movies", "Filme Verwalten"),
        ("Kinosaal-Verwaltung", "/admin/cinemas", "Kinosaal Verwaltung"),
        ("Sitzplatz-Verwaltung", "/admin/seattypes", "Sitzplatz"),
        ("Vorführung-Verwaltung", "/admin/screenings/edit", "Filmvorführungen"),
        ("Mitarbeiter-Verwaltung", "/admin/staff", "Mitarbeiter"),
        ("Ticket Scanner", "/tickets/validation", "Ticket"),
    ]

    for ten_muc, route, tieu_de_ky_vong in cac_muc_admin:
        muc = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, f"//div[contains(@class, 'DashboardListItem')][.//h3[contains(., '{ten_muc}')]]")
            )
        )
        muc.click()
        wait.until(lambda d: route in d.current_url)
        noi_dung = wait.until(
            lambda d: d.find_element(By.TAG_NAME, "body").text
            if tieu_de_ky_vong in d.find_element(By.TAG_NAME, "body").text
            else False
        )
        assert tieu_de_ky_vong in noi_dung
        _mo_dashboard(driver)


# Lệnh chạy:
# python -m pytest -v -s test_admin.py
