
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from test_access import truy_cap_website
from test_login import mo_trang_dang_nhap



# HÀM MỞ TRANG ĐĂNG KÝ
def mo_trang_dang_ky(driver):

    wait = WebDriverWait(driver, 10)

    # Lưu ý: Hàm này chỉ mở trang đăng ký.
    # Trang đăng nhập sẽ được mở ở test_full_register().

    button_register = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(., 'Registrieren')]")
        )
    )

    button_register.click()

    # Chờ giao diện đăng ký xuất hiện
    wait.until(
        lambda d: "/login" not in d.current_url
    )

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//form")
        )
    )

    print("Đã mở trang đăng ký thành công!")



# HÀM LẤY CÁC TRƯỜNG THÔNG TIN ĐĂNG KÝ
def lay_cac_truong_dang_ky(driver):

    wait = WebDriverWait(driver, 10)

    # Chờ form đăng ký xuất hiện
    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//form")
        )
    )

    # Chờ tìm thấy ít nhất 6 trường nhập liệu
    def tim_cac_truong(d):

        cac_truong = d.find_elements(
            By.CSS_SELECTOR,
            "form input:not([type='hidden']):not([type='submit']):not([type='button'])"
        )

        cac_truong_hien_thi = [
            truong for truong in cac_truong
            if truong.is_displayed() and truong.is_enabled()
        ]

        if len(cac_truong_hien_thi) >= 6:
            return cac_truong_hien_thi

        return False

    cac_truong = wait.until(tim_cac_truong)

    assert len(cac_truong) >= 6, (
        f"Không tìm thấy đủ 6 trường đăng ký! "
        f"Tìm thấy {len(cac_truong)} trường."
    )

    return cac_truong[:6]



# HÀM XÓA NỘI DUNG ĐÃ NHẬP
def xoa_thong_tin_dang_ky(driver):

    # Lấy lại danh sách các ô nhập liệu hiện tại
    cac_truong = lay_cac_truong_dang_ky(driver)

    # Xóa từng ô nhập liệu
    for i in range(len(cac_truong)):

        try:
            # Tìm lại phần tử mới nhất trước khi xóa
            cac_truong_moi = lay_cac_truong_dang_ky(driver)

            truong = cac_truong_moi[i]

            # Chờ phần tử sẵn sàng
            WebDriverWait(driver, 10).until(
                lambda d: truong.is_displayed() and truong.is_enabled()
            )

            # Xóa nội dung
            truong.clear()

        except Exception as e:
            print(f"Lỗi khi xóa ô nhập liệu thứ {i + 1}: {e}")
            raise

    print("Đã xóa toàn bộ thông tin đăng ký!")



# HÀM NHẬP THÔNG TIN ĐĂNG KÝ
def nhap_thong_tin_dang_ky(
    driver,
    ten,
    ho,
    email,
    username,
    password,
    confirm_password
):

    wait = WebDriverWait(driver, 10)

    # Lấy danh sách các trường nhập liệu hiện tại
    cac_truong = lay_cac_truong_dang_ky(driver)

    # Danh sách thông tin cần nhập
    danh_sach_thong_tin = [
        ten,
        ho,
        email,
        username,
        password,
        confirm_password
    ]

    # Nhập lần lượt thông tin vào từng trường
    for i, (truong, thong_tin) in enumerate(
        zip(cac_truong, danh_sach_thong_tin), start=1
    ):

        try:

            # Chờ trường hiển thị và được bật
            wait.until(
                lambda d: truong.is_displayed()
                and truong.is_enabled()
            )

            # Đưa trường nhập liệu vào vùng nhìn thấy
            driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});",
                truong
            )

            # Nhấn vào trường
            truong.click()

            # Xóa nội dung cũ
            truong.clear()

            # Nhập thông tin mới
            truong.send_keys(thong_tin)

        except Exception as e:

            print(f"Lỗi tại trường nhập liệu thứ {i}")
            print("Loại input:", truong.get_attribute("type"))
            print("Tên trường:", truong.get_attribute("name"))
            print("Placeholder:", truong.get_attribute("placeholder"))

            raise e

    print("Đã nhập thông tin đăng ký!")



# HÀM NHẤN NÚT ĐĂNG KÝ
def nhan_nut_dang_ky(driver):

    wait = WebDriverWait(driver, 10)

    button = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//form//button[@type='submit']"
                " | //form//button[contains(., 'Registrieren')]"
                " | //form//button[contains(., 'Đăng ký')]"
            )
        )
    )

    button.click()

    print("Đã nhấn nút đăng ký!")



# HÀM ĐĂNG KÝ TỔNG HỢP
def dang_ky(
    driver,
    ten,
    ho,
    email,
    username,
    password,
    confirm_password
):

    # 1. Xóa dữ liệu của lần kiểm thử trước
    xoa_thong_tin_dang_ky(driver)

    # 2. Nhập thông tin mới
    nhap_thong_tin_dang_ky(
        driver,
        ten,
        ho,
        email,
        username,
        password,
        confirm_password
    )

    # 3. Nhấn nút đăng ký
    nhan_nut_dang_ky(driver)


# KIỂM TRA ĐĂNG KÝ THÀNH CÔNG
def kiem_tra_dang_ky_thanh_cong(driver):

    try:
        # Chờ website chuyển khỏi trang đăng ký
        WebDriverWait(driver, 15).until(
            lambda d: "/register" not in d.current_url.lower()
        )

        # Kiểm tra đã đăng nhập thành công
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located(
                (By.XPATH, "//*[contains(., 'Logout')]")
            )
        )

        print("Đăng ký thành công và đã tự động đăng nhập!")

    except Exception:
        print("Đăng ký không thành công hoặc chưa tự động đăng nhập!")
        raise



# HÀM KIỂM TRA ĐĂNG KÝ THẤT BẠI
def kiem_tra_dang_ky_that_bai(driver):

    wait = WebDriverWait(driver, 10)

    # Chờ form đăng ký vẫn xuất hiện
    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//form")
        )
    )

    # Lấy các trường đăng ký đang hiển thị
    cac_truong = lay_cac_truong_dang_ky(driver)

    # Kiểm tra nút Logout
    logout = driver.find_elements(
        By.XPATH,
        "//*[normalize-space()='Logout']"
    )

    logout_hien_thi = [
        nut for nut in logout
        if nut.is_displayed()
    ]

    # Kiểm tra kết quả
    assert len(cac_truong) >= 6, (
        "Không tìm thấy form đăng ký!"
    )

    assert len(logout_hien_thi) == 0, (
        "Đăng ký có dấu hiệu thành công!"
    )

    print("Đăng ký thất bại như dự kiến!")



# REGFN02: BỎ TRỐNG TOÀN BỘ TRƯỜNG
def kiemthu_dky_bo_trong_tat_ca(driver):

    dang_ky(driver, "", "", "", "", "", "")

    kiem_tra_dang_ky_that_bai(driver)



# REGFN03: BỎ TRỐNG TÊN
def kiemthu_dky_bo_trong_ten(driver):

    dang_ky(
        driver,
        "",
        "Nguyen",
        "test01@gmail.com",
        "user_test01",
        "Showtime@123",
        "Showtime@123"
    )

    kiem_tra_dang_ky_that_bai(driver)



# REGFN04: BỎ TRỐNG HỌ
def kiemthu_dky_bo_trong_ho(driver):

    dang_ky(
        driver,
        "An",
        "",
        "test02@gmail.com",
        "user_test02",
        "Showtime@123",
        "Showtime@123"
    )

    kiem_tra_dang_ky_that_bai(driver)



# REGFN05: BỎ TRỐNG EMAIL
def kiemthu_dky_bo_trong_email(driver):

    dang_ky(
        driver,
        "An",
        "Nguyen",
        "",
        "user_test03",
        "Showtime@123",
        "Showtime@123"
    )

    kiem_tra_dang_ky_that_bai(driver)



# REGFN06: BỎ TRỐNG USERNAME
def kiemthu_dky_bo_trong_username(driver):

    dang_ky(
        driver,
        "An",
        "Nguyen",
        "test04@gmail.com",
        "",
        "Showtime@123",
        "Showtime@123"
    )

    kiem_tra_dang_ky_that_bai(driver)



# REGFN07: BỎ TRỐNG PASSWORD
def kiemthu_dky_bo_trong_password(driver):

    dang_ky(
        driver,
        "An",
        "Nguyen",
        "test05@gmail.com",
        "user_test05",
        "",
        ""
    )

    kiem_tra_dang_ky_that_bai(driver)



# REGFN08: BỎ TRỐNG XÁC NHẬN PASSWORD
def kiemthu_dky_bo_trong_xac_nhan_password(driver):

    dang_ky(
        driver,
        "An",
        "Nguyen",
        "test06@gmail.com",
        "user_test06",
        "Showtime@123",
        ""
    )

    kiem_tra_dang_ky_that_bai(driver)



# REGFN09: USERNAME ĐÃ TỒN TẠI
def kiemthu_dky_username_da_ton_tai(driver):

    dang_ky(
        driver,
        "An",
        "Nguyen",
        "duplicate01@gmail.com",
        "login_valid01",
        "Maika304",
        "Showtime@123"
    )

    kiem_tra_dang_ky_that_bai(driver)



# REGFN10: EMAIL THIẾU KÝ TỰ @
def kiemthu_dky_email_thieu_ky_tu_at(driver):

    dang_ky(
        driver,
        "An",
        "Nguyen",
        "testgmail.com",
        "user_test10",
        "Showtime@123",
        "Showtime@123"
    )

    kiem_tra_dang_ky_that_bai(driver)



# REGFN11: EMAIL THIẾU TÊN MIỀN
def kiemthu_dky_email_thieu_ten_mien(driver):

    dang_ky(
        driver,
        "An",
        "Nguyen",
        "test@",
        "user_test11",
        "Showtime@123",
        "Showtime@123"
    )

    kiem_tra_dang_ky_that_bai(driver)



# REGFN12: EMAIL CHỨA KHOẢNG TRẮNG
def kiemthu_dky_email_chua_khoang_trang(driver):

    dang_ky(
        driver,
        "An",
        "Nguyen",
        "test gmail@gmail.com",
        "user_test12",
        "Showtime@123",
        "Showtime@123"
    )

    kiem_tra_dang_ky_that_bai(driver)

# REGFN13: EMAIL ĐÃ TỒN TẠI
def kiemthu_dky_email_da_ton_tai(driver):

    dang_ky(
        driver,
        "An",
        "Nguyen",
        "test14@gmail.com",
        "user_test16",
        "Showtime@123",
        "Showtime@123"
    )

    kiem_tra_dang_ky_that_bai(driver)

# REGFN13: NHẬP LẠI PASSWORD KHÔNG TRÙNG KHỚP
def kiemthu_dky_password_khong_trung_khop(driver):

    dang_ky(
        driver,
        "An",
        "Nguyen",
        "test13@gmail.com",
        "user_test13",
        "Showtime@123",
        "WrongPassword@123"
    )

    kiem_tra_dang_ky_that_bai(driver)

# THÔNG TIN ĐĂNG KÝ HỢP LỆ, đăng ký thành công
def kiemthu_dky_hople(driver):

    dang_ky(
        driver,
        "An",
        "Nguyen",
        "test16@gmail.com",
        "user_test16",
        "Showtime@123",
        "Showtime@123"
    )

    kiem_tra_dang_ky_thanh_cong(driver)





# TEST CASE CHẠY TOÀN BỘ KIỂM THỬ ĐĂNG KÝ
def test_full_register():

    driver = webdriver.Chrome()

    try:

        driver.maximize_window()

        # 1. Truy cập website
        truy_cap_website(driver)

        # 2. Mở trang đăng nhập
        mo_trang_dang_nhap(driver)

        # 3. Mở trang đăng ký
        mo_trang_dang_ky(driver)

        # =====================================
        # TIẾN HÀNH 12 TRƯỜNG HỢP KIỂM THỬ
        # =====================================

        kiemthu_dky_bo_trong_tat_ca(driver)

        kiemthu_dky_bo_trong_ten(driver)

        kiemthu_dky_bo_trong_ho(driver)

        kiemthu_dky_bo_trong_email(driver)

        kiemthu_dky_bo_trong_username(driver)

        kiemthu_dky_bo_trong_password(driver)

        kiemthu_dky_bo_trong_xac_nhan_password(driver)

        kiemthu_dky_username_da_ton_tai(driver)

        kiemthu_dky_email_thieu_ky_tu_at(driver)

        kiemthu_dky_email_thieu_ten_mien(driver)

        kiemthu_dky_email_chua_khoang_trang(driver)

        kiemthu_dky_password_khong_trung_khop(driver)

        kiemthu_dky_email_da_ton_tai(driver)

        kiemthu_dky_hople(driver)

        print("Đã hoàn thành toàn bộ kiểm thử đăng ký!")

    finally:

        # Luôn đóng trình duyệt
        driver.quit()


# LỆNH CHẠY:
# python -m pytest -v -s test_dangky.py
