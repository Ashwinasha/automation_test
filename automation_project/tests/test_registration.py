# tests/test_registration.py
import csv, os, time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from pages.registration_page import RegistrationPage

CHROME_DRIVER_PATH = r"C:\Users\Admin\Downloads\chromedriver-win64\chromedriver.exe"
BRAVE_PATH = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
URL = "https://demoqa.com/automation-practice-form"

# Setup Browser
options = Options()
options.binary_location = BRAVE_PATH
options.add_argument("--start-maximized")
driver = webdriver.Chrome(service=Service(CHROME_DRIVER_PATH), options=options)

page = RegistrationPage(driver)

# Data-Driven Test
with open("data/test_data.csv", newline="") as csvfile:
    reader = csv.DictReader(csvfile)
    for idx, row in enumerate(reader, start=1):
        try:
            driver.get(URL)
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            picture_path = os.path.abspath(row['picture'])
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

            time.sleep(2)
            modal_text = page.get_modal_text()
            assert "Thanks for submitting the form" in modal_text
            page.close_modal()
            print(f"✅ Test Case {idx} Passed")
        except Exception as e:
            print(f"❌ Test Case {idx} Failed: {e}")
            page.capture_screenshot(f"test_case_{idx}_fail")

driver.quit()
