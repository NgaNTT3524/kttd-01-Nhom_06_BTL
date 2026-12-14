import re
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Tái sử dụng hàm đăng nhập từ test_login.py
from test_login import mo_trang_dang_nhap, dang_nhap



USERNAME = "Maika304"
PASSWORD = "Admin304"
TIMEOUT = 15



@pytest.fixture
def driver():
     #Khởi tạo trình duyệt Chrome trước khi test và tự động đóng sau khi xong 
    driver = webdriver.Chrome()
    driver.maximize_window()
    yield driver
    driver.quit()



def dang_nhap_he_thong(driver):
     #Mở web và đăng nhập vào hệ thống bằng tài khoản mẫu 
    mo_trang_dang_nhap(driver)
    dang_nhap(driver, USERNAME, PASSWORD)


def lay_danh_sach_phim(driver):
     #Lấy danh sách các thẻ phim đang hiển thị trên lịch chiếu 
    return driver.find_elements(By.CSS_SELECTOR, "div[class*='MovieListItem_movieListItem']")


def chon_checkbox_bo_loc(driver, ten_bo_loc, *cac_gia_tri):
     #Mở dropdown bộ lọc (Genres hoặc FSK), bấm một hoặc nhiều checkbox rồi đóng menu 
    wait = WebDriverWait(driver, TIMEOUT)
    nut_mo = wait.until(
        EC.element_to_be_clickable((By.XPATH, f"//button[normalize-space()='{ten_bo_loc}']"))
    )
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", nut_mo)
    nut_mo.click()

    # Lần lượt chọn/bỏ chọn các checkbox theo id bên trong menu đang mở
    for gia_tri in cac_gia_tri:
        checkbox = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, f"//div[contains(@class, 'dropdown-menu') and contains(@class, 'show')]//input[@id='{gia_tri}']")
            )
        )
        checkbox.click()

    # Đóng menu dropdown lại cho gọn giao diện
    nut_mo.click()



def kiem_tra_hien_thi_lich_chieu(driver):
     #1. Kiểm tra trang chủ hiển thị khu vực lịch chiếu (Programmplan) và danh sách phim 
    wait = WebDriverWait(driver, TIMEOUT)

    tieu_de = wait.until(
        EC.visibility_of_element_located((By.XPATH, "//h1[normalize-space()='Programmplan']"))
    )
    assert tieu_de.is_displayed(), "Không hiển thị tiêu đề lịch chiếu Programmplan!"

    wait.until(lambda d: len(lay_danh_sach_phim(d)) > 0)
    so_luong = len(lay_danh_sach_phim(driver))
    print(f"PASS [1/6]: Hiển thị lịch chiếu thành công ({so_luong} phim)")


def kiem_tra_loc_theo_chuong_trinh(driver):
     #2. Kiểm tra lọc lịch chiếu theo chương trình (Heute / Wochenende / Komplettes Programm) 
    wait = WebDriverWait(driver, TIMEOUT)
    so_phim_ban_dau = len(lay_danh_sach_phim(driver))

    dropdown = Select(
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "select[aria-label='Zeit aussuchen']")))
    )

    # Chọn "Heute" (Hôm nay) và kiểm tra danh sách phim cập nhật
    dropdown.select_by_value("today")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) != so_phim_ban_dau)
    so_phim_hom_nay = len(lay_danh_sach_phim(driver))
    assert 0 < so_phim_hom_nay <= so_phim_ban_dau, "Lọc theo 'Heute' trả về số phim không hợp lệ!"

    # Chọn "Wochenende" (Cuối tuần)
    dropdown.select_by_value("weekend")
    so_phim_cuoi_tuan = len(lay_danh_sach_phim(driver))
    assert 0 < so_phim_cuoi_tuan <= so_phim_ban_dau, "Lọc theo 'Wochenende' trả về số phim không hợp lệ!"

    # Trả về "Komplettes Programm" (Toàn bộ chương trình)
    dropdown.select_by_value("all")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) == so_phim_ban_dau)

    print(
        f"PASS [2/6]: Lọc theo chương trình hoạt động đúng "
        f"(Tất cả: {so_phim_ban_dau}, Hôm nay: {so_phim_hom_nay}, Cuối tuần: {so_phim_cuoi_tuan})"
    )


def kiem_tra_loc_theo_the_loai(driver):
     #3. Kiểm tra lọc phim theo thể loại (ví dụ chọn 'Action') rồi bỏ chọn để khôi phục 
    wait = WebDriverWait(driver, TIMEOUT)
    the_loai_chon = "Action"
    so_phim_ban_dau = len(lay_danh_sach_phim(driver))

    chon_checkbox_bo_loc(driver, "Genres", the_loai_chon)
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < so_phim_ban_dau)

    cac_phim_sau_loc = lay_danh_sach_phim(driver)
    assert cac_phim_sau_loc, f"Không có phim nào thuộc thể loại {the_loai_chon}!"

    # Mọi phim hiển thị sau khi lọc phải có chứa tên thể loại đã chọn
    for phim in cac_phim_sau_loc:
        assert the_loai_chon in phim.text, (
            f"Phim sau lọc không thuộc thể loại '{the_loai_chon}': {phim.text}"
        )

    # Bỏ chọn checkbox để trả lại danh sách đầy đủ cho bước tiếp theo
    chon_checkbox_bo_loc(driver, "Genres", the_loai_chon)
    wait.until(lambda d: len(lay_danh_sach_phim(d)) == so_phim_ban_dau)

    print(f"PASS [3/6]: Lọc theo thể loại '{the_loai_chon}' thành công ({len(cac_phim_sau_loc)} phim)")


def kiem_tra_loc_theo_fsk(driver):
     #4. Kiểm tra lọc phim theo độ tuổi FSK (ví dụ chọn '12') rồi bỏ chọn để khôi phục 
    wait = WebDriverWait(driver, TIMEOUT)
    fsk_chon = "12"
    so_phim_ban_dau = len(lay_danh_sach_phim(driver))

    chon_checkbox_bo_loc(driver, "FSK", fsk_chon)
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < so_phim_ban_dau)

    cac_phim_sau_loc = lay_danh_sach_phim(driver)
    assert cac_phim_sau_loc, f"Không có phim nào có FSK {fsk_chon}!"

    # Kiểm tra nhãn FSK của các phim sau khi lọc khớp với giá trị đã chọn
    for phim in cac_phim_sau_loc:
        nhan_fsk = phim.find_element(By.CSS_SELECTOR, "[class*='AgeBadge_badge']").text.strip()
        assert nhan_fsk == fsk_chon, f"Phim có FSK '{nhan_fsk}' không khớp bộ lọc '{fsk_chon}'!"

    # Bỏ chọn để trả lại danh sách ban đầu
    chon_checkbox_bo_loc(driver, "FSK", fsk_chon)
    wait.until(lambda d: len(lay_danh_sach_phim(d)) == so_phim_ban_dau)

    print(f"PASS [4/6]: Lọc theo FSK '{fsk_chon}' thành công ({len(cac_phim_sau_loc)} phim)")


def kiem_tra_loc_nhieu_the_loai(driver):
     #Kiểm tra lọc kết hợp nhiều thể loại cùng lúc (ví dụ: Action + Science Fiction) 
    wait = WebDriverWait(driver, TIMEOUT)
    cac_the_loai = ("Action", "Science Fiction")
    so_phim_ban_dau = len(lay_danh_sach_phim(driver))

    chon_checkbox_bo_loc(driver, "Genres", *cac_the_loai)
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < so_phim_ban_dau)

    cac_phim_sau_loc = lay_danh_sach_phim(driver)
    assert cac_phim_sau_loc, f"Không tìm thấy phim nào khớp cả {cac_the_loai}!"

    # Phim trả về phải chứa đầy đủ tất cả thể loại đã chọn
    for phim in cac_phim_sau_loc:
        for the_loai in cac_the_loai:
            assert the_loai in phim.text, (
                f"Phim sau lọc thiếu thể loại '{the_loai}': {phim.text}"
            )

    # Bỏ chọn để trả về danh sách ban đầu
    chon_checkbox_bo_loc(driver, "Genres", *cac_the_loai)
    wait.until(lambda d: len(lay_danh_sach_phim(d)) == so_phim_ban_dau)

    print(
        f"PASS [Bổ sung 1]: Lọc kết hợp 2 thể loại ({' + '.join(cac_the_loai)}) "
        f"thành công ({len(cac_phim_sau_loc)} phim)"
    )


def kiem_tra_loc_ket_hop_the_loai_fsk_chuong_trinh(driver):
     #Kiểm tra lọc kết hợp Thể loại + FSK, và kết hợp cả 3 bộ lọc (Chương trình + Thể loại + FSK) 
    wait = WebDriverWait(driver, TIMEOUT)
    the_loai_chon = "Action"
    fsk_chon = "12"
    so_phim_ban_dau = len(lay_danh_sach_phim(driver))

    # 1. Kết hợp Thể loại (Action) + FSK (12)
    chon_checkbox_bo_loc(driver, "Genres", the_loai_chon)
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < so_phim_ban_dau)
    so_sau_the_loai = len(lay_danh_sach_phim(driver))

    chon_checkbox_bo_loc(driver, "FSK", fsk_chon)
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < so_sau_the_loai)

    phim_the_loai_fsk = lay_danh_sach_phim(driver)
    assert phim_the_loai_fsk, f"Không có phim nào khớp {the_loai_chon} + FSK {fsk_chon}!"
    for phim in phim_the_loai_fsk:
        nhan_fsk = phim.find_element(By.CSS_SELECTOR, "[class*='AgeBadge_badge']").text.strip()
        assert the_loai_chon in phim.text and nhan_fsk == fsk_chon, (
            f"Phim không thỏa mãn {the_loai_chon} + FSK {fsk_chon}: {phim.text}"
        )

    # 2. Kết hợp thêm Chương trình (Heute) -> cả 3 điều kiện cùng lúc
    dropdown = Select(driver.find_element(By.CSS_SELECTOR, "select[aria-label='Zeit aussuchen']"))
    dropdown.select_by_value("today")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < len(phim_the_loai_fsk))

    phim_ba_dieu_kien = lay_danh_sach_phim(driver)
    assert 0 < len(phim_ba_dieu_kien) < len(phim_the_loai_fsk), (
        "Kết hợp Chương trình + Thể loại + FSK trả về số phim không hợp lệ!"
    )
    for phim in phim_ba_dieu_kien:
        nhan_fsk = phim.find_element(By.CSS_SELECTOR, "[class*='AgeBadge_badge']").text.strip()
        assert the_loai_chon in phim.text and nhan_fsk == fsk_chon, (
            f"Phim không thỏa mãn cả 3 điều kiện lọc: {phim.text}"
        )

    # Khôi phục toàn bộ bộ lọc về mặc định
    dropdown.select_by_value("all")
    chon_checkbox_bo_loc(driver, "Genres", the_loai_chon)
    chon_checkbox_bo_loc(driver, "FSK", fsk_chon)
    wait.until(lambda d: len(lay_danh_sach_phim(d)) == so_phim_ban_dau)

    print(
        f"PASS [Bổ sung 2]: Lọc kết hợp Thể loại + FSK ({len(phim_the_loai_fsk)} phim) "
        f"và + Chương trình Heute ({len(phim_ba_dieu_kien)} phim) thành công"
    )


def kiem_tra_suat_chieu_va_thoi_gian_chieu(driver):
     #5 & 6. Mở trang phim để kiểm tra hiển thị các suất chiếu (ngày, phòng) và thời gian chiếu 
    wait = WebDriverWait(driver, TIMEOUT)

    # Bấm vào phim đầu tiên để mở trang chi tiết có bảng suất chiếu
    link_phim = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//a[contains(@href, '/movies/')]"))
    )
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", link_phim)
    link_phim.click()

    wait.until(lambda d: "/movies/" in d.current_url)

    # Chờ bảng lịch chiếu (Screeningplan) xuất hiện và cuộn tới bảng
    bang_lich_chieu = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "table[class*='Screeningplan_screeningPlan']"))
    )
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", bang_lich_chieu)

    # Kiểm tra 5: Hiển thị các ngày chiếu và phòng chiếu (Kino 1, Kino 2...)
    cac_ngay = bang_lich_chieu.find_elements(By.CSS_SELECTOR, "tr[class*='Screeningplan_weekdays'] th")
    cac_phong = bang_lich_chieu.find_elements(By.CSS_SELECTOR, "tbody th")
    assert len(cac_ngay) > 0, "Không hiển thị các ngày chiếu trong lịch!"
    assert len(cac_phong) > 0, "Không hiển thị phòng chiếu (Kino) trong lịch!"

    # Kiểm tra các khung giờ chiếu có gắn link đặt vé (/ticketshop/...)
    cac_suat_chieu = bang_lich_chieu.find_elements(
        By.CSS_SELECTOR, "p[class*='ScreeningItem_time'] a[href*='/ticketshop/']"
    )
    assert len(cac_suat_chieu) > 0, "Không tìm thấy suất chiếu nào cho phim!"
    print(
        f"PASS [5/6]: Hiển thị các suất chiếu của phim "
        f"({len(cac_ngay)} ngày, {len(cac_phong)} phòng, {len(cac_suat_chieu)} suất chiếu)"
    )

    # Kiểm tra 6: Xem thời gian chiếu (định dạng giờ như 15:45, 13:40...)
    danh_sach_gio = []
    for suat in cac_suat_chieu:
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", suat)
        # Chờ hiệu ứng hiển thị (opacity > 0) hoàn tất để lấy được text giờ chiếu
        gio_chieu = wait.until(lambda d: suat.text.strip() or False)
        assert re.fullmatch(r"\d{2}:\d{2}", gio_chieu), (
            f"Thời gian chiếu không đúng định dạng HH:MM: '{gio_chieu}'"
        )
        danh_sach_gio.append(gio_chieu)

    print(f"PASS [6/6]: Xem thời gian chiếu hợp lệ -> {', '.join(danh_sach_gio)}")


# TEST CASE TỔNG 

def test_module_lich_chieu(driver):
     #Kiểm thử tổng hợp Module 4: Lịch chiếu (Showtime / Schedule) 
    print("\n BẮT ĐẦU TEST LỊCH CHIẾU ")

    # Bước chuẩn bị: Đăng nhập vào website
    dang_nhap_he_thong(driver)

    # 1. Hiển thị lịch chiếu
    kiem_tra_hien_thi_lich_chieu(driver)

    # 2. Lọc theo chương trình
    kiem_tra_loc_theo_chuong_trinh(driver)

    # 3. Lọc theo thể loại
    kiem_tra_loc_theo_the_loai(driver)

    # 4. Lọc theo FSK
    kiem_tra_loc_theo_fsk(driver)

    # Bổ sung: Lọc kết hợp nhiều điều kiện (2 thể loại cùng lúc, Thể loại + FSK + Chương trình)
    kiem_tra_loc_nhieu_the_loai(driver)
    kiem_tra_loc_ket_hop_the_loai_fsk_chuong_trinh(driver)

    # 5 & 6. Hiển thị các suất chiếu của phim & Xem thời gian chiếu
    kiem_tra_suat_chieu_va_thoi_gian_chieu(driver)

    print("HOÀN THÀNH")


# Lệnh chạy:
# python -m pytest -v -s test_schedule.py
