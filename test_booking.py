from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers import (
    TIMEOUT,
    thuc_hien_dang_nhap,
    mo_trang_dat_ve_suat_dau_tien,
    lay_cac_ghe_trong,
    lay_cac_ghe_da_chon,
    lay_tong_gia,
    chon_ghe_va_vao_gio_hang,
)


def _lay_nut_zur_kasse(driver):
    return WebDriverWait(driver, TIMEOUT).until(
        EC.presence_of_element_located(
            (By.XPATH, "//button[contains(., 'Zur Kasse gehen')]")
        )
    )


def _lay_danh_sach_ve_da_chon(driver):
    return driver.find_elements(By.CSS_SELECTOR, "ul[class*='Ticketshop_cartList'] li")


def test_dat_ve_hien_thi_suat_chieu_va_so_do_ghe(driver):
    """Kiểm tra hiển thị thông tin phim, suất chiếu, sơ đồ ghế và trạng thái giỏ hàng ban đầu."""
    thuc_hien_dang_nhap(driver)
    mo_trang_dat_ve_suat_dau_tien(driver)

    wait = WebDriverWait(driver, TIMEOUT)
    tieu_de_phim = wait.until(EC.visibility_of_element_located((By.TAG_NAME, "h1")))
    ten_rap = driver.find_element(By.CSS_SELECTOR, "h2[class*='Ticketshop_cinemaTitle']")
    assert tieu_de_phim.text.strip(), "Không hiển thị tên phim trên trang đặt vé!"
    assert "Kino" in ten_rap.text, f"Tên phòng chiếu không hợp lệ: {ten_rap.text}"

    noi_dung = driver.find_element(By.TAG_NAME, "body").text
    for nhan in ("Leinwand", "Standard", "Komfort", "Premium", "Ticket Auswahl"):
        assert nhan in noi_dung, f"Thiếu thành phần '{nhan}' trên sơ đồ ghế!"

    ghe_trong = lay_cac_ghe_trong(driver)
    assert len(ghe_trong) > 0, "Không có ghế trống nào trên sơ đồ!"

    assert lay_tong_gia(driver) == 0, "Tổng giá ban đầu phải bằng 0 €!"
    assert "Keine Tickets ausgewählt" in noi_dung, "Thiếu thông báo chưa chọn vé!"
    assert not _lay_nut_zur_kasse(driver).is_enabled(), (
        "Nút 'Zur Kasse gehen' phải bị khóa khi chưa chọn ghế!"
    )


def test_dat_ve_chon_va_bo_chon_ghe(driver):
    """Kiểm tra chọn nhiều ghế, tính tổng tiền động và bỏ chọn ghế."""
    thuc_hien_dang_nhap(driver)
    mo_trang_dat_ve_suat_dau_tien(driver)

    wait = WebDriverWait(driver, TIMEOUT)
    ghe_trong = lay_cac_ghe_trong(driver)
    assert len(ghe_trong) >= 2, "Cần ít nhất 2 ghế trống để kiểm thử chọn nhiều ghế!"

    # Chọn ghế thứ nhất
    ghe_1 = ghe_trong[0]
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", ghe_1)
    ghe_1.click()
    wait.until(lambda d: len(lay_cac_ghe_da_chon(d)) == 1)

    gia_1_ghe = lay_tong_gia(driver)
    assert gia_1_ghe > 0, "Tổng giá phải > 0 € sau khi chọn 1 ghế!"
    assert len(_lay_danh_sach_ve_da_chon(driver)) == 1, "Danh sách vé phải có 1 mục!"
    assert _lay_nut_zur_kasse(driver).is_enabled(), (
        "Nút 'Zur Kasse gehen' phải được kích hoạt sau khi chọn ghế!"
    )

    # Chọn ghế thứ hai
    ghe_2 = ghe_trong[1]
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", ghe_2)
    ghe_2.click()
    wait.until(lambda d: len(lay_cac_ghe_da_chon(d)) == 2)

    gia_2_ghe = lay_tong_gia(driver)
    assert gia_2_ghe > gia_1_ghe, "Tổng giá phải tăng khi chọn thêm ghế thứ 2!"
    assert len(_lay_danh_sach_ve_da_chon(driver)) == 2, "Danh sách vé phải có 2 mục!"

    # Bỏ chọn ghế thứ hai
    ghe_2.click()
    wait.until(lambda d: len(lay_cac_ghe_da_chon(d)) == 1)
    assert lay_tong_gia(driver) == gia_1_ghe, "Tổng giá phải quay về giá 1 ghế sau khi bỏ chọn!"

    # Bỏ chọn ghế thứ nhất -> giỏ trống trở lại
    ghe_1.click()
    wait.until(lambda d: len(lay_cac_ghe_da_chon(d)) == 0)
    assert lay_tong_gia(driver) == 0, "Tổng giá phải về 0 € khi bỏ chọn hết ghế!"
    assert not _lay_nut_zur_kasse(driver).is_enabled(), (
        "Nút 'Zur Kasse gehen' phải bị khóa lại khi bỏ chọn hết ghế!"
    )


def test_dat_ve_chuyen_sang_gio_hang(driver):
    """Kiểm tra chọn 2 ghế và chuyển sang trang giỏ hàng (/cart)."""
    thuc_hien_dang_nhap(driver)
    chon_ghe_va_vao_gio_hang(driver, so_ghe=2)

    noi_dung = driver.find_element(By.TAG_NAME, "body").text
    assert "/cart" in driver.current_url, "Không chuyển sang URL /cart!"
    assert "Ticketanzahl: 2" in noi_dung, "Số lượng vé trên /cart không đúng 2!"
    assert lay_tong_gia(driver) > 0, "Tổng giá trên /cart phải > 0 €!"


# Lệnh chạy:
# python -m pytest -v -s test_booking.py
