import re
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from helpers import (
    TIMEOUT,
    cho_trang_tai,
    kiem_tra_trang_khong_loi,
    _xoa_o_nhap,
    dieu_huong_navbar,
    kiem_tra_poster_tai_xong,
    truy_cap_website,
    mo_trang_dang_nhap,
    mo_trang_dang_ky,
    dang_ky,
    kiem_tra_dang_ky_thanh_cong,
    dang_nhap,
    dang_xuat,
    kiem_tra_dang_xuat_thanh_cong,
    lay_danh_sach_phim,
    cho_danh_sach_phim,
    lay_dong_thong_tin_phim,
    chon_checkbox_bo_loc,
    mo_chi_tiet_phim_dau_tien,
    chon_ghe_va_vao_gio_hang,
    lay_tong_gia,
)


def _kiem_tra_trang_chu_chua_dang_nhap(driver):
    """Kiểm tra danh sách phim, thông tin phim trên trang chủ khi chưa đăng nhập rồi bấm đặt vé."""
    cho_trang_tai(driver)
    kiem_tra_trang_khong_loi(driver)

    # Xác nhận đang ở trạng thái chưa đăng nhập (không hiển thị nút Logout)
    logout_hien_thi = [
        nut for nut in driver.find_elements(By.XPATH, "//*[normalize-space()='Logout']")
        if nut.is_displayed()
    ]
    assert not logout_hien_thi, "Trạng thái vẫn còn đăng nhập sau khi Logout!"

    # Kiểm tra danh sách phim và thông tin các thẻ phim (cuộn để kiểm tra đầy đủ)
    cac_the_phim = cho_danh_sach_phim(driver)
    assert len(cac_the_phim) > 0, "Trang chủ không hiển thị danh sách phim!"
    for stt, the_phim in enumerate(cac_the_phim, start=1):
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", the_phim)
        ten_phim = the_phim.find_element(By.CSS_SELECTOR, "[class*='MovieListItem_title']").text.strip()
        mo_ta = the_phim.find_element(By.CSS_SELECTOR, "[class*='MovieListItem_description']").text.strip()
        dong_thong_tin = lay_dong_thong_tin_phim(the_phim)
        anh_poster = the_phim.find_element(By.TAG_NAME, "img")

        assert ten_phim and mo_ta, f"Phim thứ {stt} thiếu tên hoặc mô tả!"
        assert re.search(r"\d+\s*min", dong_thong_tin), f"Phim '{ten_phim}' thiếu thời lượng!"
        assert kiem_tra_poster_tai_xong(driver, anh_poster), f"Poster phim '{ten_phim}' lỗi!"

    # Nhấn nút đặt vé ("Tickets buchen") của phim đầu tiên -> sang trang chi tiết phim
    driver.execute_script("window.scrollTo(0, 0);")
    mo_chi_tiet_phim_dau_tien(driver)
    print(f"PASS: Kiểm tra trang chủ trước đăng nhập ({len(cac_the_phim)} phim) và mở trang đặt vé")


def _thanh_toan_the_stripe_test(driver):
    """Mở modal thanh toán, điền thẻ test Stripe (số thẻ, hết hạn, CVC, quốc gia) và xác nhận."""
    wait = WebDriverWait(driver, 25)

    # Kiểm tra giỏ hàng trước khi bấm thanh toán
    noi_dung_cart = driver.find_element(By.TAG_NAME, "body").text
    assert "Ticketanzahl: 1" in noi_dung_cart, "Số lượng vé trong giỏ hàng không đúng!"
    assert lay_tong_gia(driver) > 0, "Tổng giá thanh toán phải > 0 €!"

    nut_bezahlen = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Bezahlen')]")))
    nut_bezahlen.click()

    # Chờ modal Bezahlung và chuyển vào iframe thanh toán của Stripe
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "div.modal.show")))
    iframe_stripe = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.modal.show iframe")))
    driver.switch_to.frame(iframe_stripe)

    # Chọn tab Thẻ và nhập đầy đủ thông tin thẻ test Stripe
    wait.until(EC.element_to_be_clickable((By.ID, "card-tab"))).click()
    wait.until(EC.visibility_of_element_located((By.ID, "payment-numberInput"))).send_keys("4242424242424242")
    driver.find_element(By.ID, "payment-expiryInput").send_keys("1228")
    driver.find_element(By.ID, "payment-cvcInput").send_keys("424")
    Select(driver.find_element(By.ID, "payment-countryInput")).select_by_value("VN")

    # Thoát khỏi iframe để bấm nút thanh toán (#submit) trong modal
    driver.switch_to.default_content()
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "div.modal.show button#submit"))).click()

    # Đợi chuyển trang kết quả và hiển thị thông báo thanh toán thành công
    wait.until(lambda d: "/ticketshop/payment/completion" in d.current_url)
    noi_dung_kq = wait.until(
        lambda d: d.find_element(By.TAG_NAME, "body").text
        if "Der Bezahlvorgang war erfolgreich!" in d.find_element(By.TAG_NAME, "body").text
        else False
    )
    assert "redirect_status=succeeded" in driver.current_url, "URL kết quả thanh toán không báo succeeded!"
    assert "Die Tickets wurden an Ihre Email gesendet" in noi_dung_kq
    print("PASS: Thanh toán thẻ test thành công và nhận được thông báo xác nhận!")


def _kiem_tra_loc_va_scroll_tren_trang_chu(driver):
    """Về trang chủ, thử các tiêu chí lọc (Chương trình, Thể loại, FSK, kết hợp) và cuộn kiểm tra."""
    wait = WebDriverWait(driver, TIMEOUT)
    dieu_huong_navbar(driver, "Home")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) > 0)
    so_phim_ban_dau = len(lay_danh_sach_phim(driver))

    def cuon_kiem_tra_phim(the_loai_ky_vong=None, fsk_ky_vong=None):
        cac_phim = lay_danh_sach_phim(driver)
        assert cac_phim, "Không có phim nào sau khi lọc!"
        for phim in cac_phim:
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", phim)
            if the_loai_ky_vong:
                assert the_loai_ky_vong in phim.text, f"Phim thiếu thể loại '{the_loai_ky_vong}'!"
            if fsk_ky_vong:
                nhan_fsk = phim.find_element(By.CSS_SELECTOR, "[class*='AgeBadge_badge']").text.strip()
                assert nhan_fsk == fsk_ky_vong, f"Phim có FSK '{nhan_fsk}' khác '{fsk_ky_vong}'!"
        driver.execute_script("window.scrollTo(0, 0);")
        return len(cac_phim)

    # 1. Lọc theo chương trình (Heute -> Wochenende -> Komplettes Programm)
    dropdown = Select(wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "select[aria-label='Zeit aussuchen']"))))
    dropdown.select_by_value("today")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) != so_phim_ban_dau)
    cuon_kiem_tra_phim()
    dropdown.select_by_value("weekend")
    cuon_kiem_tra_phim()
    dropdown.select_by_value("all")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) == so_phim_ban_dau)

    # 2. Lọc kết hợp Thể loại (Action) + FSK (12) và cuộn kiểm tra từng phim kết quả
    chon_checkbox_bo_loc(driver, "Genres", "Action")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < so_phim_ban_dau)
    so_sau_the_loai = cuon_kiem_tra_phim(the_loai_ky_vong="Action")

    chon_checkbox_bo_loc(driver, "FSK", "12")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) < so_sau_the_loai)
    so_ket_hop = cuon_kiem_tra_phim(the_loai_ky_vong="Action", fsk_ky_vong="12")

    # Khôi phục bộ lọc về mặc định
    chon_checkbox_bo_loc(driver, "Genres", "Action")
    chon_checkbox_bo_loc(driver, "FSK", "12")
    wait.until(lambda d: len(lay_danh_sach_phim(d)) == so_phim_ban_dau)
    print(f"PASS: Thực hiện lọc và scroll kiểm tra kết quả thành công ({so_ket_hop} phim khớp Action + FSK 12)")


def _cap_nhat_tai_khoan_trong_dashboard(driver, ho_moi, ten_moi, mat_khau):
    """Vào Dashboard -> Account bearbeiten, sửa họ tên, nhập lại mật khẩu, lưu và chờ thông báo."""
    wait = WebDriverWait(driver, TIMEOUT)
    dieu_huong_navbar(driver, "Dashboard")
    wait.until(lambda d: "/dashboard" in d.current_url)

    wait.until(EC.element_to_be_clickable((By.XPATH, "//*[contains(text(), 'Account bearbeiten')]"))).click()
    wait.until(lambda d: "/user/account" in d.current_url)

    o_ten = wait.until(EC.visibility_of_element_located((By.ID, "firstName")))
    _xoa_o_nhap(o_ten)
    o_ten.send_keys(ten_moi)

    o_ho = driver.find_element(By.ID, "lastName")
    _xoa_o_nhap(o_ho)
    o_ho.send_keys(ho_moi)

    o_mk = driver.find_element(By.ID, "password")
    _xoa_o_nhap(o_mk)
    o_mk.send_keys(mat_khau)

    o_mk_lap = driver.find_element(By.ID, "passwordRepeat")
    _xoa_o_nhap(o_mk_lap)
    o_mk_lap.send_keys(mat_khau)

    driver.find_element(By.XPATH, "//button[contains(., 'Änderungen speichern')]").click()

    thong_bao = wait.until(
        EC.visibility_of_element_located((By.XPATH, "//*[contains(., 'Änderungen wurden gespeichert')]"))
    )
    assert thong_bao.is_displayed(), "Không thấy thông báo lưu thay đổi tài khoản thành công!"
    print(f"PASS: Chỉnh sửa họ tên thành '{ho_moi} {ten_moi}' và lưu thành công!")


def _kiem_tra_ve_trong_meine_tickets(driver):
    """Vào Vé của tôi (Meine Tickets) và kiểm tra thông tin vé vừa thanh toán."""
    wait = WebDriverWait(driver, TIMEOUT)
    dieu_huong_navbar(driver, "Meine Tickets")
    wait.until(lambda d: "/user/tickets" in d.current_url)

    cac_ve = wait.until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div[class*='TicketListItem_listItem']"))
    )
    assert cac_ve, "Không tìm thấy vé vừa đặt trong trang Meine Tickets!"

    ve_dau = cac_ve[0]
    ten_phim = ve_dau.find_element(By.TAG_NAME, "h2").text.strip()
    phong_chieu = ve_dau.find_element(By.TAG_NAME, "h3").text.strip()
    poster = ve_dau.find_element(By.TAG_NAME, "img")
    assert ten_phim and "Kino" in phong_chieu, "Thông tin tên phim hoặc phòng chiếu trên vé không hợp lệ!"
    assert kiem_tra_poster_tai_xong(driver, poster), "Poster vé không tải thành công!"

    # Mở modal Details để kiểm tra chi tiết mã QR và vị trí ghế
    ve_dau.find_element(By.XPATH, ".//button[normalize-space()='Details']").click()
    modal = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "div.modal.show")))
    assert "Ticket" in modal.text and ten_phim in modal.text and "Sitzplätze" in modal.text
    assert modal.find_element(By.CSS_SELECTOR, ".modal-body svg").is_displayed(), "Thiếu mã QR trên vé!"

    danh_sach_ghe = modal.find_elements(By.CSS_SELECTOR, ".modal-footer .list-group-item")
    assert danh_sach_ghe and all("Reihe:" in g.text and "Platz:" in g.text for g in danh_sach_ghe), (
        "Chi tiết ghế ngồi trên vé không hợp lệ!"
    )

    modal.find_element(By.CSS_SELECTOR, "button.btn-close").click()
    wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, "div.modal.show")))
    print(f"PASS: Kiểm tra vé '{ten_phim}' ({phong_chieu}) và chi tiết QR/ghế thành công!")


def test_full_project(driver):
    print("\n BẮT ĐẦU TEST FULL PROJECT")

    suffix = int(time.time())
    username = f"e2e_{suffix}"
    email = f"e2e_{suffix}@gmail.com"
    password = "Showtime@123"

    # 1. Truy cập web -> 2. Đăng ký tài khoản -> 3. Đăng xuất
    truy_cap_website(driver)
    mo_trang_dang_nhap(driver)
    mo_trang_dang_ky(driver)
    dang_ky(driver, "An", "Nguyen", email, username, password, password)
    kiem_tra_dang_ky_thanh_cong(driver)
    dang_xuat(driver)
    kiem_tra_dang_xuat_thanh_cong(driver)

    # 4. Check giao diện Trang chủ trước khi đăng nhập và nhấn Đặt vé
    _kiem_tra_trang_chu_chua_dang_nhap(driver)

    # 5. Chọn ghế -> đến Zur Kasse gehen -> 6. Đăng nhập tại giỏ hàng
    chon_ghe_va_vao_gio_hang(driver, so_ghe = 2)
    dang_nhap(driver, username, password)

    # 7. Thanh toán bằng thẻ test Stripe -> đợi thông báo thanh toán thành công
    _thanh_toan_the_stripe_test(driver)

    # 8. Về trang chủ -> thực hiện các tiêu chí lọc và scroll kiểm tra kết quả
    _kiem_tra_loc_va_scroll_tren_trang_chu(driver)

    # 9. Vào Dashboard -> chỉnh sửa tài khoản (sửa họ tên, nhập lại mật khẩu, lưu)
    _cap_nhat_tai_khoan_trong_dashboard(driver, ho_moi="Tran", ten_moi="Binh", mat_khau=password)

    # 10. Vào Vé của tôi -> kiểm tra thông tin vé vừa mua
    _kiem_tra_ve_trong_meine_tickets(driver)

    print("HOÀN THÀNH TEST FULL PROJECT")


# Lệnh chạy:
# python -m pytest -v -s test_full_project.py
