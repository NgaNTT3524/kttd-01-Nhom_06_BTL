import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Tái sử dụng các hàm và cấu hình cơ bản từ bộ test hiện có
from test_access import truy_cap_website
from test_login import (
    mo_trang_dang_nhap,
    dang_nhap,
    dang_xuat,
    kiem_tra_dang_xuat_thanh_cong,
    _xoa_o_nhap,
)
from test_home import (
    USERNAME,
    PASSWORD,
    TIMEOUT,
    cho_trang_tai,
    kiem_tra_trang_khong_loi,
    tim_phan_tu_co_the_bam,
    thuc_hien_dang_nhap,
)
from test_schedule import lay_danh_sach_phim

BASE_URL = "https://showtime-cinema.vercel.app"


def dieu_huong_navbar(driver, *ten_goi):
    """Chuyển trang qua thanh điều hướng SPA để giữ nguyên trạng thái đăng nhập."""
    wait = WebDriverWait(driver, TIMEOUT)
    dieu_kien = " or ".join(f"normalize-space(.)='{ten}'" for ten in ten_goi)
    xpath = f"//nav//*[self::a or self::button][{dieu_kien}]"
    nut = wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", nut)
    nut.click()
    cho_trang_tai(driver)
    kiem_tra_trang_khong_loi(driver)


def mo_chi_tiet_phim_dau_tien(driver):
    """Mở trang chi tiết của phim đầu tiên trên trang chủ."""
    wait = WebDriverWait(driver, TIMEOUT)
    link_phim = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//a[contains(@href, '/movies/')]"))
    )
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", link_phim)
    driver.execute_script("arguments[0].click();", link_phim)
    wait.until(lambda d: "/movies/" in d.current_url)
    cho_trang_tai(driver)
    kiem_tra_trang_khong_loi(driver)


def mo_trang_dat_ve_suat_dau_tien(driver):
    """Từ trang chủ hoặc trang phim, mở trang đặt vé (/ticketshop/...) có ít nhất 1 ghế trống."""
    wait = WebDriverWait(driver, TIMEOUT)
    if "/movies/" not in driver.current_url:
        mo_chi_tiet_phim_dau_tien(driver)

    cac_suat = wait.until(
        EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, "a[href*='/ticketshop/']")
        )
    )
    assert cac_suat, "Không tìm thấy suất chiếu nào để đặt vé!"

    # Thử lần lượt các suất chiếu cho đến khi gặp suất còn ghế trống
    tong_suat = len(cac_suat)
    for idx in range(tong_suat):
        cac_suat_hien_tai = wait.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "a[href*='/ticketshop/']")
            )
        )
        suat = cac_suat_hien_tai[idx]
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", suat)
        driver.execute_script("arguments[0].click();", suat)
        wait.until(lambda d: "/ticketshop/" in d.current_url)
        wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, "div[class*='SeatMap_seatMap']")
            )
        )
        if lay_cac_ghe_trong(driver):
            return
        driver.back()
        wait.until(lambda d: "/movies/" in d.current_url)

    raise AssertionError("Tất cả suất chiếu của phim đều đã hết ghế trống!")


def lay_cac_ghe_trong(driver):
    """Lấy danh sách ghế còn trống (loại trừ ghế đã đặt và ô khoảng trống)."""
    return driver.find_elements(
        By.CSS_SELECTOR,
        "div[class*='Seat_seat']:not([class*='Seat_booked']):not([class*='Seat_blank'])",
    )


def lay_cac_ghe_da_chon(driver):
    """Lấy danh sách ghế đang được chọn."""
    return driver.find_elements(
        By.CSS_SELECTOR, "div[class*='Seat_seat'][class*='Seat_selected']"
    )


def lay_tong_gia(driver):
    """Đọc số tiền từ dòng 'Gesamtpreis: X €' trên trang đặt vé hoặc giỏ hàng."""
    body_text = driver.find_element(By.TAG_NAME, "body").text
    match = re.search(r"Gesamtpreis:\s*(\d+(?:[.,]\d+)?)\s*€", body_text)
    assert match, f"Không tìm thấy thông tin Gesamtpreis trong nội dung: {body_text}"
    return float(match.group(1).replace(",", "."))


def chon_ghe_va_vao_gio_hang(driver, so_ghe=1):
    """Chọn số lượng ghế trống chỉ định và bấm 'Zur Kasse gehen' để vào /cart."""
    wait = WebDriverWait(driver, TIMEOUT)
    mo_trang_dat_ve_suat_dau_tien(driver)

    ghe_trong = lay_cac_ghe_trong(driver)
    assert len(ghe_trong) >= so_ghe, (
        f"Không đủ {so_ghe} ghế trống (chỉ có {len(ghe_trong)} ghế)!"
    )

    for i in range(so_ghe):
        ghe = ghe_trong[i]
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", ghe)
        ghe.click()

    wait.until(lambda d: len(lay_cac_ghe_da_chon(d)) == so_ghe)

    nut_thanh_toan = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(., 'Zur Kasse gehen')]")
        )
    )
    nut_thanh_toan.click()
    wait.until(lambda d: "/cart" in d.current_url)
    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//h1[normalize-space()='Warenkorb']")
        )
    )
    cho_trang_tai(driver)
