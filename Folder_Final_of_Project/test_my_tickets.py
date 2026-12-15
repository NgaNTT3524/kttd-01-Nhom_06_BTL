import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers import (
    BASE_URL,
    TIMEOUT,
    cho_trang_tai,
    thuc_hien_dang_nhap,
    dieu_huong_navbar,
)


def _mo_trang_ve_cua_toi(driver):
    """Đăng nhập và điều hướng sang trang Meine Tickets (/user/tickets)."""
    thuc_hien_dang_nhap(driver)
    dieu_huong_navbar(driver, "Meine Tickets", "My Tickets", "Vé của tôi")
    wait = WebDriverWait(driver, TIMEOUT)
    wait.until(lambda d: "/user/tickets" in d.current_url)
    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//h1[normalize-space()='Meine Tickets']")
        )
    )
    # Chờ spinner biến mất (danh sách vé hoặc thông báo trống hiển thị)
    wait.until(
        lambda d: d.find_elements(By.CSS_SELECTOR, "div[class*='TicketListItem_listItem']")
        or "Keine Tickets vorhanden" in d.find_element(By.TAG_NAME, "body").text
    )


def test_quan_ly_ve_hien_thi_danh_sach(driver):
    """Kiểm tra hiển thị trang Meine Tickets và thông tin từng vé đã đặt."""
    _mo_trang_ve_cua_toi(driver)

    cac_ve = driver.find_elements(By.CSS_SELECTOR, "div[class*='TicketListItem_listItem']")
    if not cac_ve:
        noi_dung = driver.find_element(By.TAG_NAME, "body").text
        assert "Keine Tickets vorhanden" in noi_dung, (
            "Không hiển thị danh sách vé lẫn thông báo trống!"
        )
        return

    wait = WebDriverWait(driver, TIMEOUT)
    for stt, ve in enumerate(cac_ve, start=1):
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", ve)
        ten_phim = ve.find_element(By.TAG_NAME, "h2").text.strip()
        phong_chieu = ve.find_element(By.TAG_NAME, "h3").text.strip()
        assert ten_phim, f"Vé thứ {stt} thiếu tên phim!"
        assert phong_chieu, f"Vé thứ {stt} thiếu phòng chiếu!"

        poster = ve.find_element(By.TAG_NAME, "img")
        poster_ok = wait.until(
            lambda d: d.execute_script(
                "return arguments[0].complete && arguments[0].naturalWidth > 0;",
                poster,
            )
        )
        assert poster_ok, f"Poster ở vé thứ {stt} tải không thành công!"

        nut_details = ve.find_element(By.XPATH, ".//button[normalize-space()='Details']")
        assert nut_details.is_displayed() and nut_details.is_enabled(), (
            f"Vé thứ {stt} thiếu nút Details hợp lệ!"
        )


def test_quan_ly_ve_xem_chi_tiet_va_ma_qr(driver):
    """Kiểm tra mở modal chi tiết vé, hiển thị mã QR và danh sách ghế."""
    _mo_trang_ve_cua_toi(driver)

    cac_ve = driver.find_elements(By.CSS_SELECTOR, "div[class*='TicketListItem_listItem']")
    if not cac_ve:
        pytest.skip("Tài khoản hiện tại chưa có vé nào để mở modal Details.")

    wait = WebDriverWait(driver, TIMEOUT)
    ten_phim_card = cac_ve[0].find_element(By.TAG_NAME, "h2").text.strip()
    cac_ve[0].find_element(By.XPATH, ".//button[normalize-space()='Details']").click()

    modal = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "div.modal.show")))
    assert "Ticket" in modal.text, "Modal chi tiết vé thiếu tiêu đề 'Ticket'!"
    assert ten_phim_card in modal.text, "Modal chi tiết vé không hiển thị đúng tên phim!"
    assert "Sitzplätze" in modal.text, "Modal chi tiết vé thiếu mục 'Sitzplätze'!"

    qr_svg = modal.find_element(By.CSS_SELECTOR, ".modal-body svg")
    assert qr_svg.is_displayed(), "Không hiển thị mã QR trong modal chi tiết vé!"

    danh_sach_ghe = modal.find_elements(By.CSS_SELECTOR, ".modal-footer .list-group-item")
    assert len(danh_sach_ghe) > 0, "Modal chi tiết vé không liệt kê ghế ngồi!"
    for ghe in danh_sach_ghe:
        assert "Reihe:" in ghe.text and "Platz:" in ghe.text, (
            f"Thông tin ghế trong vé không đúng định dạng: {ghe.text}"
        )

    modal.find_element(By.CSS_SELECTOR, "button.btn-close").click()
    wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, "div.modal.show")))


def test_quan_ly_ve_chan_truy_cap_khi_chua_dang_nhap(driver):
    """Kiểm tra route /user/tickets tự động chuyển về /login khi chưa đăng nhập."""
    driver.get(f"{BASE_URL}/user/tickets")
    cho_trang_tai(driver)
    WebDriverWait(driver, TIMEOUT).until(lambda d: "/login" in d.current_url)
    assert "/login" in driver.current_url


# Lệnh chạy:
# python -m pytest -v -s test_my_tickets.py
