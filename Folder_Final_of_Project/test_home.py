from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers import (
    TIMEOUT,
    cho_trang_tai,
    kiem_tra_trang_khong_loi,
    tim_phan_tu_co_the_bam,
    thuc_hien_dang_nhap,
    cho_danh_sach_phim,
    kiem_tra_poster_tai_xong,
)


def kiem_tra_trang_chu(driver):
    """Kiểm tra đang ở đúng trang chủ Showtime, không lỗi và đã có nút Logout."""
    cho_trang_tai(driver)
    assert "showtime-cinema.vercel.app" in driver.current_url, "Sai URL trang chủ!"
    kiem_tra_trang_khong_loi(driver)

    nut_logout = driver.find_elements(By.XPATH, "//*[normalize-space()='Logout']")
    assert any(nut.is_displayed() for nut in nut_logout), (
        "Không tìm thấy nút Logout sau khi đăng nhập!"
    )
    print("PASS: Trang chủ hiển thị sau đăng nhập")


def kiem_tra_danh_sach_phim(driver):
    """Kiểm tra trang chủ hiển thị đầy đủ thẻ phim, tên phim và ảnh poster tải thành công."""
    cac_the_phim = cho_danh_sach_phim(driver)
    print(f"PASS: Tìm thấy {len(cac_the_phim)} thẻ phim")

    for stt, the_phim in enumerate(cac_the_phim, start=1):
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", the_phim)
        assert the_phim.text.strip(), f"Phim thứ {stt} không có thông tin!"

        anh_poster = the_phim.find_element(By.TAG_NAME, "img")
        assert kiem_tra_poster_tai_xong(driver, anh_poster), (
            f"Poster phim thứ {stt} tải không thành công!"
        )

        tieu_de = the_phim.find_element(By.CSS_SELECTOR, "[class*='MovieListItem_title']").text.strip()
        print(f"Phim {stt}: {tieu_de}")

    driver.execute_script("window.scrollTo(0, 0);")


def kiem_tra_tat_ca_bo_loc(driver):
    """Kiểm tra 3 bộ lọc trên trang chủ: Chương trình chiếu, Thể loại (Genres) và FSK."""
    wait = WebDriverWait(driver, TIMEOUT)

    bo_loc_chuong_trinh = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "select[aria-label='Zeit aussuchen']"))
    )
    assert bo_loc_chuong_trinh.is_enabled(), "Bộ lọc chương trình không thao tác được!"
    print("PASS: Bộ lọc chương trình (Zeit aussuchen) hiển thị đầy đủ")

    for ten_bo_loc in ("Genres", "FSK"):
        nut_loc = wait.until(
            EC.element_to_be_clickable((By.XPATH, f"//button[normalize-space()='{ten_bo_loc}']"))
        )
        assert nut_loc.is_displayed(), f"Không hiển thị bộ lọc {ten_bo_loc}!"
        print(f"PASS: Bộ lọc {ten_bo_loc} hiển thị và bấm được")


def kiem_tra_chuyen_trang(driver, ten_chuc_nang, *cac_ten_goi):
    """Bấm nút chuyển sang trang chức năng, kiểm tra không lỗi rồi quay lại trang chủ."""
    url_trang_chu = driver.current_url

    nut = tim_phan_tu_co_the_bam(driver, *cac_ten_goi)
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", nut)
    nut.click()

    WebDriverWait(driver, TIMEOUT).until(lambda d: d.current_url != url_trang_chu)
    cho_trang_tai(driver)
    kiem_tra_trang_khong_loi(driver)
    print(f"PASS: Chuyển đến {ten_chuc_nang} thành công ({driver.current_url})")

    driver.back()
    cho_trang_tai(driver)
    kiem_tra_trang_khong_loi(driver)


def test_home_tong_hop(driver):
    """Kịch bản tổng hợp kiểm tra toàn bộ chức năng chính trên Trang chủ sau đăng nhập."""
    print("\n========== BẮT ĐẦU TEST MODULE 2 ==========")

    thuc_hien_dang_nhap(driver)
    kiem_tra_trang_chu(driver)
    kiem_tra_danh_sach_phim(driver)
    kiem_tra_tat_ca_bo_loc(driver)
    kiem_tra_chuyen_trang(driver, "Dashboard", "Dashboard", "Bảng điều khiển")
    kiem_tra_chuyen_trang(driver, "Vé của tôi", "Meine Tickets", "My Tickets", "Vé của tôi")
    kiem_tra_chuyen_trang(driver, "Đặt vé", "Tickets buchen", "Book Tickets", "Đặt vé")

    print("\n========== HOÀN THÀNH TEST MODULE 2 ==========")


# Lệnh chạy:
# python -m pytest -v -s test_home.py
