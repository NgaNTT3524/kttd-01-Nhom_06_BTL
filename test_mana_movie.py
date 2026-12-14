import re
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from test_login import mo_trang_dang_nhap, dang_nhap

USERNAME = "Maika304"
PASSWORD = "Admin304"
TIMEOUT = 30


@pytest.fixture
def driver():
    #Khởi tạo trình duyệt Chrome trước khi test và tự động đóng sau khi xong 
    driver = webdriver.Chrome()
    driver.maximize_window()
    yield driver
    driver.quit()



def dang_nhap_he_thong(driver):
    #Mở trang web và đăng nhập vào hệ thống bằng tài khoản mẫu 
    mo_trang_dang_nhap(driver)
    dang_nhap(driver, USERNAME, PASSWORD)


def lay_danh_sach_the_phim(driver):
    #Chờ và trả về toàn bộ thẻ phim đang hiển thị trên trang 
    cac_the_phim = WebDriverWait(driver, TIMEOUT).until(
        EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, "div[class*='MovieListItem_movieListItem']")
        )
    )
    assert cac_the_phim, "Không tìm thấy danh sách phim!"
    return cac_the_phim


def lay_dong_thong_tin_phim(the_phim):
    #Lấy dòng thông tin tổng hợp của phim (FSK • Năm • Thể loại • Thời lượng) 
    the_fsk = the_phim.find_element(By.CSS_SELECTOR, "[class*='AgeBadge_badge']")
    dong_p = the_fsk.find_element(By.XPATH, "./parent::p")
    return dong_p.text.strip()


# ======================== CÁC BƯỚC KIỂM THỬ MODULE 3 ========================

def kiem_tra_hien_thi_danh_sach_phim(driver):
    #1. Kiểm tra giao diện có hiển thị danh sách phim 
    cac_the_phim = lay_danh_sach_the_phim(driver)
    assert any(phim.is_displayed() for phim in cac_the_phim), (
        "Danh sách phim không hiển thị trên màn hình!"
    )
    print(f"Hiển thị danh sách phim ({len(cac_the_phim)} phim)")


def kiem_tra_poster_phim(driver):
    #2. Kiểm tra tất cả phim đều có ảnh poster hiển thị và tải thành công 
    wait = WebDriverWait(driver, TIMEOUT)
    cac_the_phim = lay_danh_sach_the_phim(driver)

    for stt, the_phim in enumerate(cac_the_phim, start=1):
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", the_phim)
        anh_poster = the_phim.find_element(By.TAG_NAME, "img")
        assert anh_poster.is_displayed(), f"Poster phim thứ {stt} không hiển thị!"

        # Kiểm tra ảnh đã tải xong và có kích thước thực tế > 0
        poster_hop_le = wait.until(
            lambda d: d.execute_script(
                "return arguments[0].complete && arguments[0].naturalWidth > 0;",
                anh_poster
            )
        )
        assert poster_hop_le, f"Poster phim thứ {stt} bị lỗi tải ảnh!"

    print(f"Xem poster phim hợp lệ cho cả {len(cac_the_phim)} phim")


def kiem_tra_ten_mo_ta_thoi_luong(driver):
    #3. Kiểm tra mỗi phim đều có Tên phim, Mô tả và Thời lượng 
    cac_the_phim = lay_danh_sach_the_phim(driver)

    for stt, the_phim in enumerate(cac_the_phim, start=1):
        ten_phim = the_phim.find_element(
            By.CSS_SELECTOR, "[class*='MovieListItem_title']"
        ).text.strip()
        assert ten_phim, f"Phim thứ {stt} bị thiếu tên phim!"

        mo_ta = the_phim.find_element(
            By.CSS_SELECTOR, "[class*='MovieListItem_description']"
        ).text.strip()
        assert mo_ta, f"Phim '{ten_phim}' bị thiếu mô tả!"

        dong_thong_tin = lay_dong_thong_tin_phim(the_phim)
        assert re.search(r"\d+\s*min", dong_thong_tin), (
            f"Phim '{ten_phim}' bị thiếu thời lượng (min): {dong_thong_tin}"
        )

    print("Tất cả phim đều có tên phim, mô tả và thời lượng")


def kiem_tra_the_loai_phim(driver):
    #4. Kiểm tra mỗi phim đều hiển thị thông tin thể loại phim 
    cac_the_phim = lay_danh_sach_the_phim(driver)

    for stt, the_phim in enumerate(cac_the_phim, start=1):
        dong_thong_tin = lay_dong_thong_tin_phim(the_phim)
        # Định dạng chuẩn trên web: "<FSK> • <Năm (Quốc gia)> • <Thể loại> • <Thời lượng>"
        cac_phan = [phan.strip() for phan in dong_thong_tin.split("•")]
        assert len(cac_phan) >= 4 and cac_phan[2], (
            f"Phim thứ {stt} không có thông tin thể loại hợp lệ: {dong_thong_tin}"
        )

    print("Tất cả phim đều hiển thị thể loại phim")


def kiem_tra_phan_loai_fsk(driver):
    #5. Kiểm tra mỗi phim đều hiển thị phân loại độ tuổi FSK 
    cac_the_phim = lay_danh_sach_the_phim(driver)

    for stt, the_phim in enumerate(cac_the_phim, start=1):
        nhan_fsk = the_phim.find_element(By.CSS_SELECTOR, "[class*='AgeBadge_badge']")
        gia_tri_fsk = nhan_fsk.text.strip()
        assert nhan_fsk.is_displayed() and gia_tri_fsk.isdigit(), (
            f"Phim thứ {stt} có nhãn FSK không hợp lệ: '{gia_tri_fsk}'"
        )

    print("Tất cả phim đều hiển thị phân loại độ tuổi FSK")


def kiem_tra_xem_chi_tiet_phim(driver):
    #6. Bấm vào phim đầu tiên để mở trang chi tiết và kiểm tra thông tin chi tiết phim 
    wait = WebDriverWait(driver, TIMEOUT)
    the_phim_dau = lay_danh_sach_the_phim(driver)[0]
    ten_phim = the_phim_dau.find_element(
        By.CSS_SELECTOR, "[class*='MovieListItem_title']"
    ).text.strip()

    # Cuộn lên và bấm nút "Tickets buchen" của phim đầu tiên để vào trang chi tiết
    nut_chi_tiet = the_phim_dau.find_element(By.XPATH, ".//a[contains(@href, '/movies/')]")
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", nut_chi_tiet)
    nut_chi_tiet.click()

    # Chờ URL chuyển sang trang chi tiết /movies/...
    wait.until(lambda d: "/movies/" in d.current_url)
    wait.until(EC.visibility_of_element_located((By.XPATH, f"//*[contains(., '{ten_phim}')]")))

    noi_dung_chi_tiet = driver.find_element(By.TAG_NAME, "body").text
    assert ten_phim in noi_dung_chi_tiet, "Trang chi tiết không hiển thị tên phim!"
    assert "Regie" in noi_dung_chi_tiet, "Trang chi tiết thiếu thông tin đạo diễn (Regie)!"
    assert "Tickets" in noi_dung_chi_tiet, "Trang chi tiết thiếu lịch chiếu/vé (Tickets)!"
    assert "Cast" in noi_dung_chi_tiet, "Trang chi tiết thiếu danh sách diễn viên (Cast)!"

    # Kiểm tra poster trên trang chi tiết tải thành công
    anh_chi_tiet = driver.find_element(By.TAG_NAME, "img")
    poster_ok = wait.until(
        lambda d: d.execute_script(
            "return arguments[0].complete && arguments[0].naturalWidth > 0;",
            anh_chi_tiet
        )
    )
    assert poster_ok, "Poster ở trang chi tiết phim tải không thành công!"

    print(f"Xem thông tin chi tiết phim '{ten_phim}' thành công ({driver.current_url})")


# ======================== TEST CASE TỔNG MODULE 3 ========================

def test_module_quan_ly_phim(driver):
    #Kiểm thử tổng hợp Module 3: Quản lý / Hiển thị thông tin phim 
    print("\n TEST QUẢN LÝ THÔNG TIN PHIM")

    # Bước chuẩn bị: Đăng nhập vào website
    dang_nhap_he_thong(driver)

    # 1. Hiển thị danh sách phim
    kiem_tra_hien_thi_danh_sach_phim(driver)

    # 2. Xem poster phim
    kiem_tra_poster_phim(driver)

    # 3. Xem tên phim, mô tả, thời lượng
    kiem_tra_ten_mo_ta_thoi_luong(driver)

    # 4. Xem thể loại phim
    kiem_tra_the_loai_phim(driver)

    # 5. Xem phân loại độ tuổi FSK
    kiem_tra_phan_loai_fsk(driver)

    # 6. Xem thông tin chi tiết phim
    kiem_tra_xem_chi_tiet_phim(driver)

    print("HOÀN THÀNH")


# Lệnh chạy:
# python -m pytest -v -s test_mana_movie.py
