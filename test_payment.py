from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers import (
    BASE_URL,
    USERNAME,
    PASSWORD,
    TIMEOUT,
    truy_cap_website,
    cho_trang_tai,
    dang_nhap,
    _xoa_o_nhap,
    lay_tong_gia,
    chon_ghe_va_vao_gio_hang,
)


def _lay_nut_bezahlen(driver):
    return WebDriverWait(driver, TIMEOUT).until(
        EC.presence_of_element_located(
            (By.XPATH, "//button[contains(., 'Bezahlen')]")
        )
    )


def test_thanh_toan_gio_hang_trong(driver):
    """Kiểm tra vào /cart khi chưa chọn vé sẽ hiển thị thông báo giỏ hàng trống."""
    truy_cap_website(driver)
    driver.execute_script("localStorage.removeItem('cart');")
    driver.get(f"{BASE_URL}/cart")
    cho_trang_tai(driver)

    noi_dung = WebDriverWait(driver, TIMEOUT).until(
        lambda d: d.find_element(By.TAG_NAME, "body").text
        if "Warenkorb" in d.find_element(By.TAG_NAME, "body").text
        else False
    )
    assert "Warenkorb ist leer" in noi_dung, "Không hiển thị thông báo giỏ hàng trống!"


def test_thanh_toan_tab_khach_va_login_khi_chua_dang_nhap(driver):
    """Kiểm tra luồng /cart khi chưa đăng nhập: tab Login và validation tab Gast."""
    truy_cap_website(driver)
    chon_ghe_va_vao_gio_hang(driver, so_ghe=1)

    wait = WebDriverWait(driver, TIMEOUT)
    nut_bezahlen = _lay_nut_bezahlen(driver)

    # Mặc định đang ở tab Login và chưa đăng nhập -> nút Bezahlen phải bị khóa
    assert not nut_bezahlen.is_enabled(), (
        "Nút Bezahlen phải bị khóa ở tab Login khi chưa đăng nhập!"
    )

    # Chuyển sang tab Gast (Khách vãng lai)
    tab_gast = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//a[normalize-space()='Gast']"))
    )
    tab_gast.click()

    input_ten = wait.until(EC.visibility_of_element_located((By.ID, "guestFirstName")))
    input_ho = driver.find_element(By.ID, "guestLastName")
    input_email = driver.find_element(By.ID, "guestEmail")

    assert not nut_bezahlen.is_enabled(), (
        "Nút Bezahlen phải bị khóa khi bỏ trống thông tin Gast!"
    )

    # Nhập email sai định dạng -> nút Bezahlen vẫn phải bị khóa
    input_ten.send_keys("An")
    input_ho.send_keys("Nguyen")
    input_email.send_keys("email_khong_hop_le")
    assert not nut_bezahlen.is_enabled(), (
        "Nút Bezahlen phải bị khóa khi email Gast sai định dạng!"
    )

    # Nhập email hợp lệ -> nút Bezahlen được mở khóa
    _xoa_o_nhap(input_email)
    input_email.send_keys("khachhang@example.com")
    wait.until(lambda d: _lay_nut_bezahlen(d).is_enabled())
    assert nut_bezahlen.is_enabled(), (
        "Nút Bezahlen phải được kích hoạt khi thông tin Gast hợp lệ!"
    )


def test_thanh_toan_dang_nhap_tai_gio_hang_va_mo_modal_stripe(driver):
    """Tái sử dụng dang_nhap ngay tại /cart, kiểm tra tóm tắt đơn và mở modal thanh toán Stripe."""
    truy_cap_website(driver)
    chon_ghe_va_vao_gio_hang(driver, so_ghe=1)

    # Tái sử dụng hàm dang_nhap từ test_login.py trực tiếp trong tab Login của /cart
    dang_nhap(driver, USERNAME, PASSWORD)

    wait = WebDriverWait(driver, TIMEOUT)
    noi_dung = driver.find_element(By.TAG_NAME, "body").text
    assert "Ticketanzahl: 1" in noi_dung, "Thiếu số lượng vé trên giỏ hàng!"
    assert lay_tong_gia(driver) > 0, "Tổng giá thanh toán phải > 0 €!"

    nut_bezahlen = _lay_nut_bezahlen(driver)
    wait.until(lambda d: nut_bezahlen.is_enabled())
    nut_bezahlen.click()

    # Chờ modal Bezahlung và form Stripe xuất hiện
    modal = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "div.modal.show")))
    assert "Bezahlung" in modal.text, "Modal thanh toán thiếu tiêu đề 'Bezahlung'!"
    wait.until(EC.presence_of_element_located((By.ID, "payment-form")))
    wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "iframe[title='Secure payment input frame']")
        )
    )
    nut_submit = modal.find_element(By.ID, "submit")
    assert nut_submit.is_displayed(), "Thiếu nút xác nhận thanh toán trong modal!"

    # Đóng modal thanh toán an toàn
    modal.find_element(By.CSS_SELECTOR, "button.btn-close").click()
    wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, "div.modal.show")))


def test_thanh_toan_trang_ket_qua_completion(driver):
    """Kiểm tra hiển thị trang kết quả thanh toán thành công và thất bại."""
    wait = WebDriverWait(driver, TIMEOUT)

    driver.get(
        f"{BASE_URL}/ticketshop/payment/completion?redirect_status=succeeded&payment_intent=pi_test_ok"
    )
    cho_trang_tai(driver)
    noi_dung_ok = wait.until(
        lambda d: d.find_element(By.TAG_NAME, "body").text
        if "Der Bezahlvorgang war erfolgreich!" in d.find_element(By.TAG_NAME, "body").text
        else False
    )
    assert "Die Tickets wurden an Ihre Email gesendet" in noi_dung_ok

    driver.get(
        f"{BASE_URL}/ticketshop/payment/completion?redirect_status=failed&payment_intent=pi_test_err"
    )
    cho_trang_tai(driver)
    noi_dung_err = wait.until(
        lambda d: d.find_element(By.TAG_NAME, "body").text
        if "Beim Bezahlvorgang ist ein Fehler aufgetreten" in d.find_element(By.TAG_NAME, "body").text
        else False
    )
    assert "pi_test_err" in noi_dung_err


# Lệnh chạy:
# python -m pytest -v -s test_payment.py
