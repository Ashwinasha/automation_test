from selenium.webdriver.common.by import By
from pages.base_page import BasePage
import time, os

class RegistrationPage(BasePage):
    FIRST_NAME = (By.ID, "firstName")
    LAST_NAME = (By.ID, "lastName")
    EMAIL = (By.ID, "userEmail")
    PHONE = (By.ID, "userNumber")
    SUBJECTS = (By.ID, "subjectsInput")
    UPLOAD = (By.ID, "uploadPicture")
    ADDRESS = (By.ID, "currentAddress")
    STATE = (By.ID, "react-select-3-input")
    CITY = (By.ID, "react-select-4-input")
    SUBMIT = (By.ID, "submit")
    MODAL_TITLE = (By.ID, "example-modal-sizes-title-lg")
    CLOSE_MODAL = (By.ID, "closeLargeModal")

    def GENDER(self, gender):
        return (By.XPATH, f"//label[text()='{gender}']")

    def HOBBY(self, hobby):
        return (By.XPATH, f"//label[text()='{hobby}']")

    def fill_form(self, first_name, last_name, email, gender, phone, subjects, hobby, picture, address, state, city):
        self.send_keys(self.FIRST_NAME, first_name)
        self.send_keys(self.LAST_NAME, last_name)
        self.send_keys(self.EMAIL, email)
        self.click(self.GENDER(gender))
        self.send_keys(self.PHONE, phone)

        # Subjects: wait for autocomplete dropdown
        self.send_keys(self.SUBJECTS, subjects)
        time.sleep(0.5)
        self.driver.find_element(*self.SUBJECTS).send_keys("\n")

        self.click(self.HOBBY(hobby))

        # File upload: ensure absolute path
        file_path = os.path.abspath(picture)
        self.send_keys(self.UPLOAD, file_path)

        self.send_keys(self.ADDRESS, address)
        self.send_keys(self.STATE, state + "\n")
        self.send_keys(self.CITY, city + "\n")

        # Scroll and click submit
        self.driver.execute_script("window.scrollBy(0, 200);")
        self.click(self.SUBMIT)

    # ------------------ New validation methods ------------------

    def get_input_value(self, by_locator):
        """Returns the value of a text input field"""
        return self.driver.find_element(*by_locator).get_attribute("value")

    def is_gender_selected(self, gender):
        """Returns True if the gender radio button is selected"""
        element = self.driver.find_element(*self.GENDER(gender))
        input_elem = element.find_element(By.XPATH, "./preceding-sibling::input")
        return input_elem.is_selected()

    def is_hobby_selected(self, hobby):
        """Returns True if the hobby checkbox is selected"""
        element = self.driver.find_element(*self.HOBBY(hobby))
        input_elem = element.find_element(By.XPATH, "./preceding-sibling::input")
        return input_elem.is_selected()

    def is_file_uploaded(self):
        """Returns True if file upload has a file"""
        value = self.driver.find_element(*self.UPLOAD).get_attribute("value")
        return bool(value)

    def get_modal_text(self):
        return self.get_text(self.MODAL_TITLE)

    def close_modal(self):
        self.click(self.CLOSE_MODAL)
