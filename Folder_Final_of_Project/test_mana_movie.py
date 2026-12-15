import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers import (
    TIMEOUT,
    thuc_hien_dang_nhap,
    cho_danh_sach_phim,
    lay_dong_thong_tin_phim,
    kiem_tra_poster_tai_xong,
    mo_chi_tiet_phim_dau_tien,
)


def kiem_tra_hien_thi_danh_sach_phim(driver):
    """1. Kiểm tra giao diện có hiển thị danh sách phim."""
    cac_the_phim = cho_danh_sach_phim(driver)
    assert any(phim.is_displayed() for phim in cac_the_phim), (
        "Danh sách phim không hiển thị trên màn hình!"
    )
    print(f"PASS [1/6]: Hiển thị danh sách phim ({len(cac_the_phim)} phim)")


def kiem_tra_poster_phim(driver):
    """2. Kiểm tra tất cả phim đều có ảnh poster hiển thị và tải thành công."""
    cac_the_phim = cho_danh_sach_phim(driver)
    for stt, the_phim in enumerate(cac_the_phim, start=1):
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", the_phim)
        anh_poster = the_phim.find_element(By.TAG_NAME, "img")
        assert kiem_tra_poster_tai_xong(driver, anh_poster), (
            f"Poster phim thứ {stt} không hiển thị hoặc bị lỗi tải ảnh!"
        )

    print(f"PASS [2/6]: Xem poster phim hợp lệ cho cả {len(cac_the_phim)} phim")


def kiem_tra_ten_mo_ta_thoi_luong(driver):
    """3. Kiểm tra mỗi phim đều có Tên phim, Mô tả và Thời lượng."""
    for stt, the_phim in enumerate(cho_danh_sach_phim(driver), start=1):
        ten_phim = the_phim.find_element(By.CSS_SELECTOR, "[class*='MovieListItem_title']").text.strip()
        mo_ta = the_phim.find_element(By.CSS_SELECTOR, "[class*='MovieListItem_description']").text.strip()
        dong_thong_tin = lay_dong_thong_tin_phim(the_phim)

        assert ten_phim, f"Phim thứ {stt} bị thiếu tên phim!"
        assert mo_ta, f"Phim '{ten_phim}' bị thiếu mô tả!"
        assert re.search(r"\d+\s*min", dong_thong_tin), (
            f"Phim '{ten_phim}' bị thiếu thời lượng (min): {dong_thong_tin}"
        )

    print("PASS [3/6]: Tất cả phim đều có tên phim, mô tả và thời lượng")


def kiem_tra_the_loai_phim(driver):
    """4. Kiểm tra mỗi phim đều hiển thị thông tin thể loại phim."""
    for stt, the_phim in enumerate(cho_danh_sach_phim(driver), start=1):
        dong_thong_tin = lay_dong_thong_tin_phim(the_phim)
        cac_phan = [phan.strip() for phan in dong_thong_tin.split("•")]
        assert len(cac_phan) >= 4 and cac_phan[2], (
            f"Phim thứ {stt} không có thông tin thể loại hợp lệ: {dong_thong_tin}"
        )

    print("PASS [4/6]: Tất cả phim đều hiển thị thể loại phim")


def kiem_tra_phan_loai_fsk(driver):
    """5. Kiểm tra mỗi phim đều hiển thị phân loại độ tuổi FSK."""
    for stt, the_phim in enumerate(cho_danh_sach_phim(driver), start=1):
        nhan_fsk = the_phim.find_element(By.CSS_SELECTOR, "[class*='AgeBadge_badge']")
        gia_tri_fsk = nhan_fsk.text.strip()
        assert nhan_fsk.is_displayed() and gia_tri_fsk.isdigit(), (
            f"Phim thứ {stt} có nhãn FSK không hợp lệ: '{gia_tri_fsk}'"
        )

    print("PASS [5/6]: Tất cả phim đều hiển thị phân loại độ tuổi FSK")


def kiem_tra_xem_chi_tiet_phim(driver):
    """6. Mở trang chi tiết phim đầu tiên và kiểm tra đầy đủ thông tin chi tiết."""
    ten_phim = cho_danh_sach_phim(driver)[0].find_element(
        By.CSS_SELECTOR, "[class*='MovieListItem_title']"
    ).text.strip()

    mo_chi_tiet_phim_dau_tien(driver)
    WebDriverWait(driver, TIMEOUT).until(
        EC.visibility_of_element_located((By.XPATH, f"//*[contains(., '{ten_phim}')]"))
    )

    noi_dung = driver.find_element(By.TAG_NAME, "body").text
    for muc_bat_buoc in (ten_phim, "Regie", "Tickets", "Cast"):
        assert muc_bat_buoc in noi_dung, f"Trang chi tiết thiếu mục '{muc_bat_buoc}'!"

    anh_chi_tiet = driver.find_element(By.TAG_NAME, "img")
    assert kiem_tra_poster_tai_xong(driver, anh_chi_tiet), (
        "Poster ở trang chi tiết phim tải không thành công!"
    )

    print(f"PASS [6/6]: Xem thông tin chi tiết phim '{ten_phim}' thành công ({driver.current_url})")


def test_module_quan_ly_phim(driver):
    """Kiểm thử tổng hợp Module 3: Quản lý / Hiển thị thông tin phim."""
    print("\n========== BẮT ĐẦU TEST MODULE 3: QUẢN LÝ PHIM ==========")

    thuc_hien_dang_nhap(driver)
    kiem_tra_hien_thi_danh_sach_phim(driver)
    kiem_tra_poster_phim(driver)
    kiem_tra_ten_mo_ta_thoi_luong(driver)
    kiem_tra_the_loai_phim(driver)
    kiem_tra_phan_loai_fsk(driver)
    kiem_tra_xem_chi_tiet_phim(driver)

    print("========== HOÀN THÀNH TEST MODULE 3 ==========")


# Lệnh chạy:
# python -m pytest -v -s test_mana_movie.py
