
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Hàm tái sử dụng: Truy cập web Showtime
def truy_cap_website(driver):

    driver.maximize_window()
    driver.get("https://showtime-cinema.vercel.app/")

    wait = WebDriverWait(driver, 15)

    wait.until(
        EC.presence_of_element_located((By.TAG_NAME, "body"))
    )

    assert "showtime-cinema.vercel.app" in driver.current_url

    print("Truy cập website Showtime thành công")

# test khả năng truy cập của hàm
def test_access():

    driver = webdriver.Chrome()

    try:
        truy_cap_website(driver)

    finally:
        driver.quit()

# python -m pytest -v -s test_access.py