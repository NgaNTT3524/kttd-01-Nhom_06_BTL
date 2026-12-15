import re
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# CẤU HÌNH DÙNG CHUNG 
BASE_URL = "https://showtime-cinema.vercel.app"
USERNAME = "Maika304"
PASSWORD = "Admin304"
TIMEOUT = 15


# TRANG WEB & PHẦN TỬ DÙNG CHUNG 

def cho_trang_tai(driver, timeout=TIMEOUT):
    """Chờ trang web tải hoàn tất (có thẻ body và readyState = complete)."""
    wait = WebDriverWait(driver, timeout)
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    wait.until(lambda d: d.execute_script("return document.readyState") == "complete")


def kiem_tra_trang_khong_loi(driver):
    """Đảm bảo trang có nội dung và không gặp lỗi 404."""
    noi_dung = driver.find_element(By.TAG_NAME, "body").text.strip()
    assert noi_dung, "Trang hiển thị nội dung trống!"
    assert "404" not in noi_dung, "Trang hiển thị lỗi 404!"
    assert "This page could not be found" not in noi_dung, "Trang không tồn tại!"


def _xoa_o_nhap(element):
    """Xóa sạch nội dung ô nhập liệu (tương thích React/controlled input thay cho .clear())."""
    element.click()
    element.send_keys(Keys.CONTROL, "a")
    element.send_keys(Keys.BACKSPACE)


def tim_phan_tu_co_the_bam(driver, *ten_goi):
    """Tìm thẻ <a> hoặc <button> đầu tiên có chữ khớp với danh sách tên truyền vào."""
    dieu_kien = " or ".join(f"normalize-space(.)='{ten}'" for ten in ten_goi)
    xpath = f"//*[self::a or self::button][{dieu_kien}]"
    return WebDriverWait(driver, TIMEOUT).until(
        EC.element_to_be_clickable((By.XPATH, xpath))
    )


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


def kiem_tra_poster_tai_xong(driver, anh_element, timeout=TIMEOUT):
    """Kiểm tra thẻ <img> đã hiển thị, tải xong và có kích thước thực tế > 0."""
    return WebDriverWait(driver, timeout).until(
        lambda d: anh_element.is_displayed()
        and d.execute_script(
            "return arguments[0].complete && arguments[0].naturalWidth > 0;",
            anh_element,
        )
    )


# ======================== TRUY CẬP, ĐĂNG NHẬP & ĐĂNG XUẤT ========================

def truy_cap_website(driver):
    """Mở website Showtime và xác nhận vào đúng tên miền."""
    driver.maximize_window()
    driver.get(f"{BASE_URL}/")
    cho_trang_tai(driver)
    assert "showtime-cinema.vercel.app" in driver.current_url
    print("Truy cập website Showtime thành công")


def mo_trang_dang_nhap(driver):
    """Truy cập website và mở form đăng nhập từ thanh điều hướng."""
    truy_cap_website(driver)
    wait = WebDriverWait(driver, TIMEOUT)

    nut_login = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//*[normalize-space()='Đăng nhập' or normalize-space()='Login']")
        )
    )
    nut_login.click()

    wait.until(
        EC.visibility_of_element_located((By.XPATH, "//button[contains(., 'Einloggen')]"))
    )
    print("Đã mở trang đăng nhập")


def nhap_thong_tin(driver, username, password):
    """Xóa dữ liệu cũ và nhập Username, Password vào form đăng nhập."""
    wait = WebDriverWait(driver, TIMEOUT)

    input_username = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//input[contains(@placeholder, 'Benutzernamen')]")
        )
    )
    _xoa_o_nhap(input_username)
    if username:
        input_username.send_keys(username)

    input_password = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//input[contains(@placeholder, 'Passwort')]")
        )
    )
    _xoa_o_nhap(input_password)
    if password:
        input_password.send_keys(password)

    print("Đã nhập thông tin đăng nhập")


def nhan_nut_dang_nhap(driver):
    """Nhấn nút Einloggen trên form đăng nhập."""
    button = WebDriverWait(driver, TIMEOUT).until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Einloggen')]"))
    )
    button.click()
    print("Đã nhấn nút đăng nhập")


def dang_nhap(driver, username, password):
    """Nhập thông tin, nhấn đăng nhập và xác nhận nút Logout xuất hiện."""
    nhap_thong_tin(driver, username, password)
    nhan_nut_dang_nhap(driver)

    logout = WebDriverWait(driver, TIMEOUT).until(
        EC.visibility_of_element_located((By.XPATH, "//*[normalize-space()='Logout']"))
    )
    assert logout.is_displayed(), "Đăng nhập không thành công!"
    print("Đăng nhập thành công!")


def thuc_hien_dang_nhap(driver):
    """Mở trang web, đăng nhập bằng tài khoản mặc định và chờ trang tải xong."""
    mo_trang_dang_nhap(driver)
    dang_nhap(driver, USERNAME, PASSWORD)
    cho_trang_tai(driver)
    print("PASS: Đăng nhập thành công")


def dang_xuat(driver):
    """Nhấn nút Logout trên thanh điều hướng."""
    nut_logout = WebDriverWait(driver, TIMEOUT).until(
        EC.element_to_be_clickable((By.XPATH, "//*[normalize-space()='Logout']"))
    )
    nut_logout.click()
    print("Đã nhấn nút Logout")


def kiem_tra_dang_xuat_thanh_cong(driver):
    """Chờ nút Logout biến mất để xác nhận đã đăng xuất thành công."""
    WebDriverWait(driver, TIMEOUT).until(
        EC.invisibility_of_element_located((By.XPATH, "//*[normalize-space()='Logout']"))
    )
    print("Đăng xuất thành công!")


def mo_trang_dang_ky(driver):
    """Từ trang đăng nhập, bấm nút Registrieren để mở form đăng ký."""
    wait = WebDriverWait(driver, TIMEOUT)
    button_register = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Registrieren')]"))
    )
    button_register.click()

    wait.until(lambda d: "/login" not in d.current_url)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//form")))
    print("Đã mở trang đăng ký thành công!")


def lay_cac_truong_dang_ky(driver):
    """Lấy 6 ô nhập liệu đang hiển thị trong form đăng ký."""
    wait = WebDriverWait(driver, TIMEOUT)
    wait.until(EC.visibility_of_element_located((By.XPATH, "//form")))

    def tim_cac_truong(d):
        cac_truong = d.find_elements(
            By.CSS_SELECTOR,
            "form input:not([type='hidden']):not([type='submit']):not([type='button'])",
        )
        hien_thi = [t for t in cac_truong if t.is_displayed() and t.is_enabled()]
        return hien_thi if len(hien_thi) >= 6 else False

    return wait.until(tim_cac_truong)[:6]


def dang_ky(driver, ten, ho, email, username, password, confirm_password):
    """Xóa dữ liệu cũ, nhập 6 trường thông tin và nhấn nút đăng ký."""
    wait = WebDriverWait(driver, TIMEOUT)
    cac_truong = lay_cac_truong_dang_ky(driver)
    du_lieu = [ten, ho, email, username, password, confirm_password]

    for truong, gia_tri in zip(cac_truong, du_lieu):
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", truong)
        _xoa_o_nhap(truong)
        if gia_tri:
            truong.send_keys(gia_tri)

    nut_dang_ky = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//form//button[@type='submit']"
                " | //form//button[contains(., 'Registrieren')]"
                " | //form//button[contains(., 'Đăng ký')]",
            )
        )
    )
    nut_dang_ky.click()


def kiem_tra_dang_ky_thanh_cong(driver):
    """Xác nhận chuyển khỏi trang đăng ký và tự động đăng nhập (thấy nút Logout)."""
    wait = WebDriverWait(driver, TIMEOUT)
    wait.until(lambda d: "/register" not in d.current_url.lower())
    wait.until(EC.visibility_of_element_located((By.XPATH, "//*[normalize-space()='Logout']")))
    print("PASS: Đăng ký thành công và đã tự động đăng nhập!")


# ======================== PHIM & BỘ LỌC LỊCH CHIẾU ========================

def lay_danh_sach_phim(driver):
    """Lấy danh sách các thẻ phim đang hiển thị trên trang chủ."""
    return driver.find_elements(By.CSS_SELECTOR, "div[class*='MovieListItem_movieListItem']")


def cho_danh_sach_phim(driver):
    """Chờ và trả về danh sách thẻ phim (khác rỗng) trên trang chủ."""
    cac_the_phim = WebDriverWait(driver, TIMEOUT).until(
        EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, "div[class*='MovieListItem_movieListItem']")
        )
    )
    assert cac_the_phim, "Không tìm thấy danh sách phim!"
    return cac_the_phim


def lay_dong_thong_tin_phim(the_phim):
    """Lấy dòng thông tin tổng hợp của phim (FSK • Năm • Thể loại • Thời lượng)."""
    the_fsk = the_phim.find_element(By.CSS_SELECTOR, "[class*='AgeBadge_badge']")
    return the_fsk.find_element(By.XPATH, "./parent::p").text.strip()


def chon_checkbox_bo_loc(driver, ten_bo_loc, *cac_gia_tri):
    """Mở dropdown bộ lọc (Genres hoặc FSK), bấm một hoặc nhiều checkbox rồi đóng menu."""
    wait = WebDriverWait(driver, TIMEOUT)
    nut_mo = wait.until(
        EC.element_to_be_clickable((By.XPATH, f"//button[normalize-space()='{ten_bo_loc}']"))
    )
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", nut_mo)
    nut_mo.click()

    for gia_tri in cac_gia_tri:
        checkbox = wait.until(
            EC.element_to_be_clickable(
                (
                    By.XPATH,
                    f"//div[contains(@class, 'dropdown-menu') and contains(@class, 'show')]//input[@id='{gia_tri}']",
                )
            )
        )
        checkbox.click()

    nut_mo.click()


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


# ======================== ĐẶT VÉ & GIỎ HÀNG ========================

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
