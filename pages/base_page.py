from decimal import Decimal

from selenium.common.exceptions import ElementClickInterceptedException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def parse_price(value):
    return Decimal(value.removeprefix("$").replace(",", ""))


class BasePage:
    def __init__(self, driver, highlighter=None):
        self.driver = driver
        self.wait = WebDriverWait(driver, 20, ignored_exceptions=(StaleElementReferenceException,))
        self.highlighter = highlighter

    def visible(self, selector):
        locate = EC.visibility_of_element_located((By.CSS_SELECTOR, selector))

        def highlight_visible(driver):
            element = locate(driver)
            if element and self.highlighter:
                try:
                    self.highlighter.mark(driver, element)
                except StaleElementReferenceException:
                    return False
            return element

        return self.wait.until(highlight_visible, message=f"Expected visible element: {selector}")

    def click(self, selector):
        locate = EC.element_to_be_clickable((By.CSS_SELECTOR, selector))

        def click_when_ready(driver):
            element = locate(driver)
            if not element:
                return False
            if self.highlighter:
                self.highlighter.mark(driver, element)
            try:
                element.click()
                return True
            except ElementClickInterceptedException:
                # A covering element can still block a visible, enabled control.
                return False

        self.wait.until(click_when_ready, message=f"Expected unobstructed clickable element: {selector}")

    def fill(self, selector, value):
        def fill_when_ready(driver):
            field = EC.element_to_be_clickable((By.CSS_SELECTOR, selector))(driver)
            if not field:
                return False
            if self.highlighter:
                self.highlighter.mark(driver, field)
            field.clear()
            if value:
                field.send_keys(value)
            return True

        self.wait.until(fill_when_ready, message=f"Expected editable element: {selector}")

    def text(self, selector):
        def read_text(driver):
            element = EC.visibility_of_element_located((By.CSS_SELECTOR, selector))(driver)
            if not element:
                return False
            if self.highlighter:
                self.highlighter.mark(driver, element)
            return (element.text.strip(),)

        return self.wait.until(read_text, message=f"Expected visible text element: {selector}")[0]

    def notification(self):
        notice = self.visible("#bar-notification .bar-notification")
        status = notice.get_attribute("class").split()[-1]
        message = notice.text.strip()
        self.click("#bar-notification .bar-notification .close")
        self.wait.until(EC.invisibility_of_element(notice))
        return status, message
