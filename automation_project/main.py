# test_registration.py
import os
import csv
import time
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from pages.registration_page import RegistrationPage

# ---------------- Configuration ----------------
CHROME_DRIVER_PATH = r"C:\Users\Admin\Downloads\chromedriver-win64\chromedriver-win64\chromedriver.exe"
BRAVE_PATH = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
URL = "https://demoqa.com/automation-practice-form"
DATA_FILE = "data/test_data.csv"
SCREENSHOT_DIR = "screenshots"

os.makedirs(SCREENSHOT_DIR, exist_ok=True)

# ---------------- Pytest Fixtures ----------------
@pytest.fixture(scope="module")
def driver():
    options = Options()
    options.binary_location = BRAVE_PATH
    options.add_argument("--start-maximized")
    driver = webdriver.Chrome(service=Service(CHROME_DRIVER_PATH), options=options)
    yield driver
    driver.quit()

# ---------------- Load CSV Data ----------------
def load_test_data():
    if not os.path.exists(DATA_FILE):
        raise FileNotFoundError(f"CSV file not found: {DATA_FILE}")
    with open(DATA_FILE, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        return list(reader)

# ---------------- Parametrized Test ----------------
@pytest.mark.parametrize("row", load_test_data())
def test_registration_form(driver, row):
    page = RegistrationPage(driver)
    driver.get(URL)
    time.sleep(1)

    picture_path = os.path.abspath(row['picture'])
    filename = f"{row['first_name']}_{row['last_name']}_fail"

    try:
        page.fill_form(
            first_name=row['first_name'],
            last_name=row['last_name'],
            email=row['email'],
            gender=row['gender'],
            phone=row['phone'],
            subjects=row['subjects'],
            hobby=row['hobby'],
            picture=picture_path,
            address=row['address'],
            state=row['state'],
            city=row['city']
        )

        time.sleep(2)  # wait for modal
        modal_text = page.get_modal_text()
        assert "Thanks for submitting the form" in modal_text, "Submission modal text mismatch"
        page.close_modal()

    except Exception as e:
        # Ensure screenshot always captured
        page.capture_screenshot(filename)
        raise  # Re-raise exception so pytest marks the test as failed
