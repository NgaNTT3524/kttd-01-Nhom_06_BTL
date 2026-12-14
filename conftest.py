import pytest
from selenium import webdriver


@pytest.fixture
def driver():
    """Khởi tạo trình duyệt Chrome dùng chung cho các module kiểm thử mới."""
    chrome = webdriver.Chrome()
    chrome.maximize_window()
    yield chrome
    chrome.quit()
