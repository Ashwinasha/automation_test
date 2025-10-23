from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time, os

# === CONFIGURATION ===
URL = "https://demoqa.com/automation-practice-form"
SCREENSHOT_DIR = "screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

chrome_driver_path = r"C:\Users\Admin\Downloads\chromedriver-win64\chromedriver-win64\chromedriver.exe"
brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"

options = Options()
options.binary_location = brave_path
options.add_argument("--start-maximized")

service = Service(chrome_driver_path)
driver = webdriver.Chrome(service=service, options=options)
wait = WebDriverWait(driver, 10)


def capture_screenshot(name):
    driver.save_screenshot(os.path.join(SCREENSHOT_DIR, f"{name}.png"))


def hide_ads():
    driver.execute_script("""
    let ads = document.querySelectorAll('iframe[id^="google_ads_iframe"], div[id^="ad"]');
    ads.forEach(ad => ad.style.display = 'none');
    """)


def fill_form(first_name="", last_name="", email="", gender="", phone="",
              subject="", hobby="", picture="", address="", state="", city=""):
    driver.get(URL)
    hide_ads()
    # Fill inputs
    if first_name:
        driver.find_element(By.ID, "firstName").send_keys(first_name)
    if last_name:
        driver.find_element(By.ID, "lastName").send_keys(last_name)
    if email:
        driver.find_element(By.ID, "userEmail").send_keys(email)
    if gender:
        gender_label = driver.find_element(By.XPATH, f"//label[text()='{gender}']")
        driver.execute_script("arguments[0].scrollIntoView(true);", gender_label)
        wait.until(EC.element_to_be_clickable((By.XPATH, f"//label[text()='{gender}']"))).click()
    if phone:
        driver.find_element(By.ID, "userNumber").send_keys(phone)
    if subject:
        subject_box = driver.find_element(By.ID, "subjectsInput")
        subject_box.send_keys(subject)
        subject_box.send_keys("\n")
    if hobby:
        hobby_checkbox = driver.find_element(By.XPATH, f"//label[text()='{hobby}']")
        driver.execute_script("arguments[0].scrollIntoView(true);", hobby_checkbox)
        wait.until(EC.element_to_be_clickable((By.XPATH, f"//label[text()='{hobby}']"))).click()
    if picture:
        driver.find_element(By.ID, "uploadPicture").send_keys(os.path.abspath(picture))
    if address:
        driver.find_element(By.ID, "currentAddress").send_keys(address)
    if state:
        state_input = driver.find_element(By.ID, "react-select-3-input")
        state_input.send_keys(state + "\n")
    if city:
        city_input = driver.find_element(By.ID, "react-select-4-input")
        city_input.send_keys(city + "\n")


def submit_form():
    submit_btn = driver.find_element(By.ID, "submit")
    driver.execute_script("arguments[0].scrollIntoView(true);", submit_btn)
    wait.until(EC.element_to_be_clickable((By.ID, "submit"))).click()


def close_modal():
    close_btn = driver.find_element(By.ID, "closeLargeModal")
    driver.execute_script("arguments[0].scrollIntoView(true);", close_btn)
    wait.until(EC.element_to_be_clickable((By.ID, "closeLargeModal"))).click()


# === TEST CASE 1: Valid submission ===
def test_valid_submission():
    try:
        fill_form(
            first_name="Ashwin",
            last_name="Venu",
            email="ashwin@example.com",
            gender="Male",
            phone="0771234567",
            subject="Maths",
            hobby="Sports",
            picture="valid_image.jpg",
            address="123 Demo Street, Colombo",
            state="NCR",
            city="Delhi"
        )
        submit_form()
        success = wait.until(EC.presence_of_element_located((By.ID, "example-modal-sizes-title-lg")))
        assert "Thanks for submitting the form" in success.text
        close_modal()
        print("✅ Test 1 Passed: Valid submission")
    except Exception as e:
        print("❌ Test 1 Failed:", e)
        capture_screenshot("test_valid_submission_fail")


# === TEST CASE 2: Blank mandatory fields ===
def test_blank_fields():
    try:
        fill_form()  # Leave all fields blank
        submit_form()
        time.sleep(1)
        modals = driver.find_elements(By.ID, "example-modal-sizes-title-lg")
        assert len(modals) == 0, "Form submitted with blank mandatory fields!"
        print("✅ Test 2 Passed: Blank field validation")
    except Exception as e:
        print("❌ Test 2 Failed:", e)
        capture_screenshot("test_blank_fields_fail")


# === TEST CASE 3: Invalid email ===
def test_invalid_email():
    try:
        fill_form(first_name="Test", email="invalid_email")
        submit_form()
        time.sleep(1)
        modals = driver.find_elements(By.ID, "example-modal-sizes-title-lg")
        assert len(modals) == 0, "Form submitted with invalid email!"
        print("✅ Test 3 Passed: Invalid email handled")
    except Exception as e:
        print("❌ Test 3 Failed:", e)
        capture_screenshot("test_invalid_email_fail")


# === TEST CASE 4: Invalid file upload (non-image) ===
def test_invalid_file_upload():
    try:
        fill_form(picture="invalid_file.pdf")
        uploaded = driver.find_element(By.ID, "uploadPicture").get_attribute("value")
        assert uploaded.lower().endswith((".jpg", ".jpeg", ".png")), "Non-image file uploaded!"
        print("✅ Test 4 Passed: File upload validation")
    except Exception as e:
        print("❌ Test 4 Failed:", e)
        capture_screenshot("test_invalid_file_upload_fail")


# === TEST CASE 5: XSS injection ===
def test_xss_input():
    try:
        fill_form(first_name="<script>alert('xss')</script>")
        submit_form()
        time.sleep(2)
        try:
            alert = driver.switch_to.alert
            print("❌ XSS Vulnerability Detected!")
            alert.dismiss()
            capture_screenshot("test_xss_fail")
        except:
            print("✅ Test 5 Passed: XSS safely ignored")
    except Exception as e:
        print("❌ Test 5 Error:", e)
        capture_screenshot("test_xss_error")


# === RUN ALL TESTS ===
if __name__ == "__main__":
    test_valid_submission()
    test_blank_fields()
    test_invalid_email()
    test_invalid_file_upload()
    test_xss_input()
    driver.quit()
    print("\n🎯 All tests completed. Check 'screenshots' folder for failures.")
