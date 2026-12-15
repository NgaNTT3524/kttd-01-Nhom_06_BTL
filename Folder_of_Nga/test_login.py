
import pytest  # Thư viện chạy kiểm thử tự động pytest

from selenium import webdriver  # Điều khiển trình duyệt Chrome
from selenium.webdriver.common.by import By  # Chọn kiểu định vị phần tử (XPATH, ID, CSS...)
from selenium.webdriver.common.keys import Keys  # Gửi phím bàn phím (Ctrl, A, Backspace) để xóa input React
from selenium.webdriver.support.ui import WebDriverWait  # Cơ chế chờ tường minh (Explicit Wait)
from selenium.webdriver.support import expected_conditions as EC  # Các điều kiện chờ (hiển thị, click được...)
from selenium.common.exceptions import TimeoutException  # Ngoại lệ khi hết thời gian chờ của WebDriverWait

from test_access import truy_cap_website  # Tái sử dụng hàm mở trang web Showtime từ test_access.py


# KHỞI TẠO TRÌNH DUYỆT
@pytest.fixture  # Fixture của pytest: tự động khởi tạo và đóng trình duyệt cho mỗi test case
def driver():

    driver = webdriver.Chrome()  # Mở trình duyệt Google Chrome mới
    driver.maximize_window()  # Phóng to cửa sổ trình duyệt hết màn hình

    yield driver  # Trả driver cho hàm test sử dụng và tạm dừng tại đây cho đến khi test chạy xong

    driver.quit()  # Đóng hoàn toàn trình duyệt sau khi test kết thúc (dù PASS hay FAIL)


# MỞ TRANG ĐĂNG NHẬP
# Hàm mở trang đăng nhập từ thanh điều hướng trang Showtime
def mo_trang_dang_nhap(driver):

    # Truy cập website Showtime
    truy_cap_website(driver)

    # Tạo bộ chờ tối đa 15 giây
    wait = WebDriverWait(driver, 15)

    # Chờ nút Đăng nhập / Login trên thanh điều hướng có thể bấm được
    button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//*[normalize-space()='Đăng nhập' or normalize-space()='Login']")
        )
    )

    button.click()  # Nhấn nút để chuyển sang giao diện đăng nhập

    # Chờ nút Einloggen xuất hiện để xác nhận trang đăng nhập đã tải xong
    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//button[contains(., 'Einloggen')]")
        )
    )

    print("Đã mở trang đăng nhập")




# Hàm xóa nội dung ô nhập liệu (tương thích React/controlled input thay cho .clear())
def _xoa_o_nhap(element):
    element.click()  # Focus vào ô nhập liệu
    element.send_keys(Keys.CONTROL, "a")  # Bôi đen toàn bộ nội dung đang có (Ctrl + A)
    element.send_keys(Keys.BACKSPACE)  # Xóa bằng phím Backspace để React cập nhật state về rỗng

# NHẬP THÔNG TIN ĐĂNG NHẬP
# Hàm nhập Username và Password
def nhap_thong_tin(driver, username, password):

    wait = WebDriverWait(driver, 15)  # Chờ tối đa 15 giây cho các ô nhập liệu hiển thị

    # Tìm ô Username theo placeholder
    input_username = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//input[contains(@placeholder, 'Benutzernamen')]")
        )
    )

    # Xóa sạch dữ liệu cũ (tránh dính state React) và chỉ nhập khi username không rỗng
    _xoa_o_nhap(input_username)
    if username:
        input_username.send_keys(username)

    # Tìm ô Password theo placeholder
    input_password = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//input[contains(@placeholder, 'Passwort')]")
        )
    )

    # Xóa sạch mật khẩu cũ (tránh giữ lại mật khẩu từ bước trước) và chỉ nhập khi password không rỗng
    _xoa_o_nhap(input_password)
    if password:
        input_password.send_keys(password)

    print("Đã nhập thông tin đăng nhập")



# XÓA THÔNG TIN ĐĂNG NHẬP
# Hàm xóa toàn bộ thông tin trong các ô textbox
def xoa_thong_tin_dang_nhap(driver):

    # Tìm ô Username và xóa sạch nội dung + React state
    input_username = driver.find_element(
        By.XPATH,
        "//input[contains(@placeholder, 'Benutzernamen')]"
    )
    _xoa_o_nhap(input_username)

    # Tìm ô Password và xóa sạch nội dung + React state
    input_password = driver.find_element(
        By.XPATH,
        "//input[contains(@placeholder, 'Passwort')]"
    )
    _xoa_o_nhap(input_password)

    print("Đã xóa toàn bộ thông tin đăng nhập")



# NHẤN NÚT ĐĂNG NHẬP
# Hàm nhấn button đăng nhập
def nhan_nut_dang_nhap(driver):

    wait = WebDriverWait(driver, 15)  # Chờ tối đa 15 giây

    # Chờ nút Einloggen sẵn sàng để nhấn
    button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(., 'Einloggen')]")
        )
    )

    button.click()  # Thực hiện nhấn nút đăng nhập

    print("Đã nhấn nút đăng nhập")



# KIỂM TRA ĐĂNG NHẬP THÀNH CÔNG
# Hàm đăng nhập bằng tài khoản hợp lệ được truyền vào
def dang_nhap(driver, username, password):

    # Nhập thông tin đăng nhập
    nhap_thong_tin(driver, username, password)

    # Nhấn nút đăng nhập
    nhan_nut_dang_nhap(driver)

    wait = WebDriverWait(driver, 15)  # Chờ tối đa 15 giây để hệ thống xử lý đăng nhập

    # Chờ nút Logout xuất hiện (dấu hiệu đã đăng nhập thành công)
    logout = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='Logout']")
        )
    )

    # Khẳng định nút Logout đang hiển thị trên giao diện
    assert logout.is_displayed(), "Đăng nhập không thành công!"

    print("Đăng nhập thành công!")



# KIỂM TRA ĐĂNG NHẬP THẤT BẠI
# Hàm kiểm tra đăng nhập với thông tin không hợp lệ (kỳ vọng KHÔNG đăng nhập được)
def kiem_tra_dang_nhap_that_bai(driver, username, password):

    # Nhập thông tin đăng nhập không hợp lệ / bỏ trống
    nhap_thong_tin(driver, username, password)

    # Nhấn nút đăng nhập
    nhan_nut_dang_nhap(driver)

    # Chờ tối đa 3 giây xem nút Logout có xuất hiện ngoài dự kiến không
    try:
        WebDriverWait(driver, 3).until(
            EC.visibility_of_element_located((
                By.XPATH,
                "//*[normalize-space()='Logout']"
            ))
        )
        # Nếu Logout xuất hiện dù thông tin sai -> đánh FAIL test ngay
        pytest.fail("PHÁT HIỆN LỖI: Đăng nhập thành công dù thông tin không hợp lệ!")
    except TimeoutException:
        # Hết 3 giây không thấy Logout -> đăng nhập đã bị chặn đúng như kỳ vọng
        pass

    # Đảm bảo người dùng vẫn đang ở trang đăng nhập (nút Einloggen vẫn hiển thị)
    login_button = WebDriverWait(driver, 5).until(
        EC.visibility_of_element_located((
            By.XPATH,
            "//button[contains(., 'Einloggen')]"
        ))
    )
    assert login_button.is_displayed(), "Giao diện đăng nhập không còn hiển thị!"




# Hàm nhấn nút đăng xuất
def dang_xuat(driver):

    wait = WebDriverWait(driver, 15)

    # Tìm nút Logout
    nut_logout = wait.until(
        EC.element_to_be_clickable((
            By.XPATH,
            "//*[normalize-space()='Logout']"
        ))
    )

    # Nhấn Logout
    nut_logout.click()

    print("Đã nhấn nút Logout")



# Kiểm tra xem đăng xuất thành công chưa 
def kiem_tra_dang_xuat_thanh_cong(driver):

    wait = WebDriverWait(driver, 15)

    # Chờ nút Logout biến mất khỏi thanh công cụ
    wait.until(
        EC.invisibility_of_element_located((
            By.XPATH,
            "//*[normalize-space()='Logout']"
        ))
    )

    print("Nút Logout đã biến mất!")
    print("Đăng xuất thành công!")



# KIỂM THỬ TOÀN BỘ CHỨC NĂNG ĐĂNG NHẬP
def test_full_login(driver):

    # 1. Truy cập website và mở trang đăng nhập
    mo_trang_dang_nhap(driver)

    # 2. Đăng nhập khi bỏ trống tất cả thông tin -> kỳ vọng thất bại
    kiem_tra_dang_nhap_that_bai(driver, "", "")
    print("PASS: Bỏ trống tất cả thông tin")

    # 3. Đăng nhập khi bỏ trống Username -> kỳ vọng thất bại
    xoa_thong_tin_dang_nhap(driver)
    kiem_tra_dang_nhap_that_bai(
        driver,
        "",
        "Showtime@123"
    )
    print("PASS: Bỏ trống Username")

    # 4. Đăng nhập khi bỏ trống Password -> kỳ vọng thất bại
    xoa_thong_tin_dang_nhap(driver)
    kiem_tra_dang_nhap_that_bai(
        driver,
        "login_valid01",
        ""
    )
    print("PASS: Bỏ trống Password")

    # 5. Đăng nhập với Username không tồn tại -> kỳ vọng thất bại
    xoa_thong_tin_dang_nhap(driver)
    kiem_tra_dang_nhap_that_bai(
        driver,
        "username_khong_ton_tai_123",
        "Showtime@123"
    )
    print("PASS: Username không tồn tại")

    # 6. Đăng nhập với Password sai -> kỳ vọng thất bại
    xoa_thong_tin_dang_nhap(driver)
    kiem_tra_dang_nhap_that_bai(
        driver,
        "Maika304",
        "PasswordSai123"
    )
    print("PASS: Password sai")

    # 7. Đăng nhập thành công với tài khoản hợp lệ -> kỳ vọng thành công
    xoa_thong_tin_dang_nhap(driver)
    dang_nhap(
        driver,
        "Maika304",
        "Admin304"
    )
    print("PASS: Đăng nhập với tài khoản hợp lệ")

    print("ĐÃ HOÀN THÀNH TOÀN BỘ KIỂM THỬ ĐĂNG NHẬP!")

    # 8. Nhấn nút đăng xuất
    dang_xuat(driver)

    # 9. Kiểm tra đăng xuất thành công chưa
    kiem_tra_dang_xuat_thanh_cong(driver)


# python -m pytest -v -s test_login.py