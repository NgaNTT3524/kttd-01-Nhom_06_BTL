import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Tái sử dụng hàm đăng nhập từ test_login.py
from test_login import mo_trang_dang_nhap, dang_nhap



USERNAME = "Maika304"
PASSWORD = "Admin304"
TIMEOUT = 15


@pytest.fixture
def driver():
    # Khởi tạo trình duyệt Chrome trước khi test và tự động đóng sau khi xong.
    driver = webdriver.Chrome()
    driver.maximize_window()
    yield driver
    driver.quit()



def cho_trang_tai(driver):
    #Chờ trang web tải hoàn tất (có thẻ body và readyState = complete).
    wait = WebDriverWait(driver, TIMEOUT)
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    wait.until(lambda d: d.execute_script("return document.readyState") == "complete")


def kiem_tra_trang_khong_loi(driver):
    #Đảm bảo trang có nội dung và không gặp lỗi 404.
    noi_dung = driver.find_element(By.TAG_NAME, "body").text.strip()
    assert noi_dung, "Trang hiển thị nội dung trống!"
    assert "404" not in noi_dung, "Trang hiển thị lỗi 404!"
    assert "This page could not be found" not in noi_dung, "Trang không tồn tại!"


def tim_phan_tu_co_the_bam(driver, *ten_goi):
    #Tìm thẻ <a> hoặc <button> đầu tiên có chữ khớp với danh sách tên truyền vào.
    dieu_kien = " or ".join(f"normalize-space(.)='{ten}'" for ten in ten_goi)
    xpath = f"//*[self::a or self::button][{dieu_kien}]"
    return WebDriverWait(driver, TIMEOUT).until(
        EC.element_to_be_clickable((By.XPATH, xpath))
    )


def thuc_hien_dang_nhap(driver):
    #Mở web, vào trang đăng nhập và đăng nhập bằng tài khoản mẫu.
    mo_trang_dang_nhap(driver)
    dang_nhap(driver, USERNAME, PASSWORD)
    cho_trang_tai(driver)
    print("PASS: Đăng nhập thành công")


def kiem_tra_trang_chu(driver):
    #Kiểm tra đang ở đúng trang chủ Showtime, không lỗi và đã có nút Logout.
    cho_trang_tai(driver)
    assert "showtime-cinema.vercel.app" in driver.current_url, "Sai URL trang chủ!"
    kiem_tra_trang_khong_loi(driver)

    nut_logout = driver.find_elements(By.XPATH, "//*[normalize-space()='Logout']")
    assert any(nut.is_displayed() for nut in nut_logout), (
        "Không tìm thấy nút Logout sau khi đăng nhập!"
    )
    print("PASS: Trang chủ hiển thị sau đăng nhập")


def kiem_tra_danh_sach_phim(driver):
    #Kiểm tra trang chủ có hiển thị thẻ phim, tên phim và ảnh poster tải thành công.
    wait = WebDriverWait(driver, TIMEOUT)

    # Chờ danh sách thẻ phim xuất hiện trên trang chủ
    cac_the_phim = wait.until(
        EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, "div[class*='MovieListItem_movieListItem']")
        )
    )
    assert cac_the_phim, "Không tìm thấy danh sách phim trên trang chủ!"
    print(f"PASS: Tìm thấy {len(cac_the_phim)} thẻ phim")

    # Kiểm tra từng thẻ phim: có thông tin và ảnh poster tải xong (naturalWidth > 0)
    for stt, the_phim in enumerate(cac_the_phim, start=1):
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", the_phim)

        thong_tin = the_phim.text.strip()
        assert thong_tin, f"Phim thứ {stt} không có thông tin!"

        anh_poster = the_phim.find_element(By.TAG_NAME, "img")
        poster_da_tai = wait.until(
            lambda d: d.execute_script(
                "return arguments[0].complete && arguments[0].naturalWidth > 0;",
                anh_poster
            )
        )
        assert poster_da_tai, f"Poster phim thứ {stt} tải không thành công!"

        tieu_de = the_phim.find_element(By.CSS_SELECTOR, "[class*='MovieListItem_title']").text.strip()
        print(f"Phim {stt}: {tieu_de}")

    # Cuộn về đầu trang để chuẩn bị kiểm tra bộ lọc và thanh điều hướng
    driver.execute_script("window.scrollTo(0, 0);")


def kiem_tra_tat_ca_bo_loc(driver):
    #Kiểm tra 3 bộ lọc trên trang chủ: Chương trình chiếu, Thể loại (Genres) và FSK.#
    wait = WebDriverWait(driver, TIMEOUT)

    # 1. Bộ lọc thời gian chiếu (Komplettes Programm / Heute / Wochenende)
    bo_loc_chuong_trinh = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "select[aria-label='Zeit aussuchen']"))
    )
    assert bo_loc_chuong_trinh.is_enabled(), "Bộ lọc chương trình không thao tác được!"
    print("PASS: Bộ lọc chương trình (Zeit aussuchen) hiển thị đầy đủ")

    # 2. Hai nút lọc dạng dropdown: Genres và FSK
    for ten_bo_loc in ("Genres", "FSK"):
        nut_loc = wait.until(
            EC.element_to_be_clickable((By.XPATH, f"//button[normalize-space()='{ten_bo_loc}']"))
        )
        assert nut_loc.is_displayed(), f"Không hiển thị bộ lọc {ten_bo_loc}!"
        print(f"PASS: Bộ lọc {ten_bo_loc} hiển thị và bấm được")


def kiem_tra_chuyen_trang(driver, ten_chuc_nang, *cac_ten_goi):
    #Bấm nút chuyển sang trang chức năng, kiểm tra không lỗi rồi quay lại trang chủ.#
    url_trang_chu = driver.current_url

    nut = tim_phan_tu_co_the_bam(driver, *cac_ten_goi)
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", nut)
    nut.click()

    # Chờ chuyển sang URL mới và tải xong trang
    WebDriverWait(driver, TIMEOUT).until(lambda d: d.current_url != url_trang_chu)
    cho_trang_tai(driver)
    kiem_tra_trang_khong_loi(driver)
    print(f"PASS: Chuyển đến {ten_chuc_nang} thành công ({driver.current_url})")

    # Quay lại trang chủ để tiếp tục kiểm tra mục kế tiếp
    driver.back()
    cho_trang_tai(driver)
    kiem_tra_trang_khong_loi(driver)


# TEST CASE TỔNG

def test_home_tong_hop(driver):
    # Kịch bản tổng hợp kiểm tra toàn bộ chức năng chính trên Trang chủ sau đăng nhập.
    print("\n TEST CÁC THÀNH PHẦN VÀ CHỨC NĂNG Ở TRANG CHỦ")

    # Bước 1: Đăng nhập vào hệ thống
    thuc_hien_dang_nhap(driver)

    # Bước 2: Kiểm tra trạng thái trang chủ sau đăng nhập
    kiem_tra_trang_chu(driver)

    # Bước 3: Kiểm tra danh sách phim và poster
    kiem_tra_danh_sach_phim(driver)

    # Bước 4: Kiểm tra 3 bộ lọc phim
    kiem_tra_tat_ca_bo_loc(driver)

    # Bước 5: Kiểm tra điều hướng đến Dashboard
    kiem_tra_chuyen_trang(driver, "Dashboard", "Dashboard", "Bảng điều khiển")

    # Bước 6: Kiểm tra điều hướng đến Vé của tôi
    kiem_tra_chuyen_trang(driver, "Vé của tôi", "Meine Tickets", "My Tickets", "Vé của tôi")

    # Bước 7: Kiểm tra điều hướng đến trang Đặt vé
    kiem_tra_chuyen_trang(driver, "Đặt vé", "Tickets buchen", "Book Tickets", "Đặt vé")

    print("\n HOÀN THÀNH TEST CÁC GIAO DIỆN VÀ CHỨC NĂNG Ở TRANG CHỦ")


# Lệnh chạy:
# python -m pytest -v -s test_home.py
