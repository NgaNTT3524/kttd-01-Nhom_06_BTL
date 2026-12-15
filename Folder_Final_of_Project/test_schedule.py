import re
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers import (
    TIMEOUT,
    thuc_hien_dang_nhap,
    lay_danh_sach_phim,
    chon_checkbox_bo_loc,
    mo_chi_tiet_phim_dau_tien,
)


def _xac_nhan_phim_khop_dieu_kien(driver, cac_the_loai=(), fsk=None):
    """Kiểm tra mọi phim đang hiển thị đều khớp toàn bộ thể loại và độ tuổi FSK đã chọn."""
    cac_phim = lay_danh_sach_phim(driver)
    assert cac_phim, "Không tìm thấy phim nào khớp điều kiện lọc!"

    for phim in cac_phim:
        noi_dung = phim.text
        for the_loai in cac_the_loai:
            assert the_loai in noi_dung, f"Phim thiếu thể loại '{the_loai}': {noi_dung}"
        if fsk is not None:
            nhan_fsk = phim.find_element(By.CSS_SELECTOR, "[class*='AgeBadge_badge']").text.strip()
            assert nhan_fsk == fsk, f"Phim có FSK '{nhan_fsk}' không khớp '{fsk}'!"

    return len(cac_phim)


def kiem_tra_hien_thi_lich_chieu(driver):
    """1. Kiểm tra trang chủ hiển thị khu vực lịch chiếu (Programmplan) và danh sách phim."""
    wait = WebDriverWait(driver, TIMEOUT)
    tieu_de = wait.until(
        EC.visibility_of_element_located((By.XPATH, "//h1[normalize-space()='Programmplan']"))
    )
    assert tieu_de.is_displayed(), "Không hiển thị tiêu đề lịch chiếu Programmplan!"

    wait.until(lambda d: len(lay_danh_sach_phim(d)) > 0)
    print(f"PASS [1/6]: Hiển thị lịch chiếu thành công ({len(lay_danh_sach_phim(driver))} phim)")


def kiem_tra_loc_theo_chuong_trinh(driver):
    """2. Kiểm tra lọc lịch chiếu theo chương trình (Heute / Wochenende / Komplettes Programm)."""
    wait = WebDriverWait(driver, TIMEOUT)
    so_phim_ban_dau = len(lay_danh_sach_phim(driver))

    dropdown = Select(
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "select[aria-label='Zeit aussuchen']")))
    )

    dropdown.select_by_value("today")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) != so_phim_ban_dau)
    so_phim_hom_nay = len(lay_danh_sach_phim(driver))
    assert 0 < so_phim_hom_nay <= so_phim_ban_dau, "Lọc theo 'Heute' trả về số phim không hợp lệ!"

    dropdown.select_by_value("weekend")
    so_phim_cuoi_tuan = len(lay_danh_sach_phim(driver))
    assert 0 < so_phim_cuoi_tuan <= so_phim_ban_dau, "Lọc theo 'Wochenende' trả về số phim không hợp lệ!"

    dropdown.select_by_value("all")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) == so_phim_ban_dau)

    print(
        f"PASS [2/6]: Lọc theo chương trình đúng "
        f"(Tất cả: {so_phim_ban_dau}, Hôm nay: {so_phim_hom_nay}, Cuối tuần: {so_phim_cuoi_tuan})"
    )


def kiem_tra_loc_theo_the_loai(driver):
    """3. Kiểm tra lọc phim theo một thể loại rồi bỏ chọn để khôi phục."""
    wait = WebDriverWait(driver, TIMEOUT)
    so_phim_ban_dau = len(lay_danh_sach_phim(driver))

    chon_checkbox_bo_loc(driver, "Genres", "Action")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < so_phim_ban_dau)
    so_phim_sau_loc = _xac_nhan_phim_khop_dieu_kien(driver, cac_the_loai=("Action",))

    chon_checkbox_bo_loc(driver, "Genres", "Action")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) == so_phim_ban_dau)
    print(f"PASS [3/6]: Lọc theo thể loại 'Action' thành công ({so_phim_sau_loc} phim)")


def kiem_tra_loc_theo_fsk(driver):
    """4. Kiểm tra lọc phim theo độ tuổi FSK rồi bỏ chọn để khôi phục."""
    wait = WebDriverWait(driver, TIMEOUT)
    so_phim_ban_dau = len(lay_danh_sach_phim(driver))

    chon_checkbox_bo_loc(driver, "FSK", "12")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < so_phim_ban_dau)
    so_phim_sau_loc = _xac_nhan_phim_khop_dieu_kien(driver, fsk="12")

    chon_checkbox_bo_loc(driver, "FSK", "12")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) == so_phim_ban_dau)
    print(f"PASS [4/6]: Lọc theo FSK '12' thành công ({so_phim_sau_loc} phim)")


def kiem_tra_loc_nhieu_the_loai(driver):
    """Kiểm tra lọc kết hợp 2 thể loại cùng lúc (Action + Science Fiction)."""
    wait = WebDriverWait(driver, TIMEOUT)
    cac_the_loai = ("Action", "Science Fiction")
    so_phim_ban_dau = len(lay_danh_sach_phim(driver))

    chon_checkbox_bo_loc(driver, "Genres", *cac_the_loai)
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < so_phim_ban_dau)
    so_phim_sau_loc = _xac_nhan_phim_khop_dieu_kien(driver, cac_the_loai=cac_the_loai)

    chon_checkbox_bo_loc(driver, "Genres", *cac_the_loai)
    wait.until(lambda d: len(lay_danh_sach_phim(d)) == so_phim_ban_dau)
    print(
        f"PASS [Bổ sung 1]: Lọc kết hợp 2 thể loại ({' + '.join(cac_the_loai)}) "
        f"thành công ({so_phim_sau_loc} phim)"
    )


def kiem_tra_loc_ket_hop_the_loai_fsk_chuong_trinh(driver):
    """Kiểm tra lọc kết hợp Thể loại + FSK và kết hợp cả 3 bộ lọc cùng lúc."""
    wait = WebDriverWait(driver, TIMEOUT)
    so_phim_ban_dau = len(lay_danh_sach_phim(driver))

    # 1. Thể loại (Action) + FSK (12)
    chon_checkbox_bo_loc(driver, "Genres", "Action")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < so_phim_ban_dau)
    so_sau_the_loai = len(lay_danh_sach_phim(driver))

    chon_checkbox_bo_loc(driver, "FSK", "12")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < so_sau_the_loai)
    so_the_loai_fsk = _xac_nhan_phim_khop_dieu_kien(driver, cac_the_loai=("Action",), fsk="12")

    # 2. Thêm điều kiện Chương trình (Heute) -> tùy ngày có thể giữ nguyên hoặc ít hơn
    dropdown = Select(driver.find_element(By.CSS_SELECTOR, "select[aria-label='Zeit aussuchen']"))
    dropdown.select_by_value("today")
    time.sleep(0.5)

    cac_phim_hom_nay = lay_danh_sach_phim(driver)
    assert len(cac_phim_hom_nay) <= so_the_loai_fsk, (
        "Số phim khi thêm lọc Heute không được vượt quá lúc chưa lọc!"
    )
    if cac_phim_hom_nay:
        _xac_nhan_phim_khop_dieu_kien(driver, cac_the_loai=("Action",), fsk="12")

    # Khôi phục toàn bộ bộ lọc về mặc định
    dropdown.select_by_value("all")
    chon_checkbox_bo_loc(driver, "Genres", "Action")
    chon_checkbox_bo_loc(driver, "FSK", "12")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) == so_phim_ban_dau)

    print(
        f"PASS [Bổ sung 2]: Lọc kết hợp Thể loại + FSK ({so_the_loai_fsk} phim) "
        f"và + Chương trình Heute ({len(cac_phim_hom_nay)} phim) thành công"
    )


def kiem_tra_suat_chieu_va_thoi_gian_chieu(driver):
    """5 & 6. Mở trang chi tiết phim đầu tiên để kiểm tra ngày, phòng chiếu và giờ chiếu."""
    wait = WebDriverWait(driver, TIMEOUT)
    mo_chi_tiet_phim_dau_tien(driver)

    bang_lich_chieu = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, "table[class*='Screeningplan_screeningPlan']"))
    )
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", bang_lich_chieu)

    cac_ngay = bang_lich_chieu.find_elements(By.CSS_SELECTOR, "tr[class*='Screeningplan_weekdays'] th")
    cac_phong = bang_lich_chieu.find_elements(By.CSS_SELECTOR, "tbody th")
    cac_suat_chieu = bang_lich_chieu.find_elements(
        By.CSS_SELECTOR, "p[class*='ScreeningItem_time'] a[href*='/ticketshop/']"
    )
    assert len(cac_ngay) > 0 and len(cac_phong) > 0 and len(cac_suat_chieu) > 0, (
        "Bảng lịch chiếu thiếu ngày, phòng hoặc suất chiếu!"
    )
    print(
        f"PASS [5/6]: Hiển thị các suất chiếu ({len(cac_ngay)} ngày, {len(cac_phong)} phòng, {len(cac_suat_chieu)} suất)"
    )

    danh_sach_gio = []
    for suat in cac_suat_chieu:
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", suat)
        gio_chieu = wait.until(lambda d: suat.text.strip() or False)
        assert re.fullmatch(r"\d{2}:\d{2}", gio_chieu), (
            f"Thời gian chiếu không đúng định dạng HH:MM: '{gio_chieu}'"
        )
        danh_sach_gio.append(gio_chieu)

    print(f"PASS [6/6]: Xem thời gian chiếu hợp lệ -> {', '.join(danh_sach_gio)}")


def test_module_lich_chieu(driver):
    """Kiểm thử tổng hợp Module 4: Lịch chiếu (Showtime / Schedule)."""
    print("\n========== BẮT ĐẦU TEST MODULE 4: LỊCH CHIẾU ==========")

    thuc_hien_dang_nhap(driver)
    kiem_tra_hien_thi_lich_chieu(driver)
    kiem_tra_loc_theo_chuong_trinh(driver)
    kiem_tra_loc_theo_the_loai(driver)
    kiem_tra_loc_theo_fsk(driver)
    kiem_tra_loc_nhieu_the_loai(driver)
    kiem_tra_loc_ket_hop_the_loai_fsk_chuong_trinh(driver)
    kiem_tra_suat_chieu_va_thoi_gian_chieu(driver)

    print("========== HOÀN THÀNH TEST MODULE 4 ==========")


# Lệnh chạy:
# python -m pytest -v -s test_schedule.py
