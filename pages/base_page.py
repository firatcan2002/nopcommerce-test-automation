from decimal import Decimal

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def parse_price(value):
    return Decimal(value.removeprefix("$").replace(",", ""))


class BasePage:
    def __init__(self, driver, highlighter=None):
        self.driver = driver
        self.wait = WebDriverWait(driver, 20)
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
        self.visible(selector).click()

    def fill(self, selector, value):
        field = self.visible(selector)
        field.clear()
        if value:
            field.send_keys(value)

    def text(self, selector):
        return self.visible(selector).text.strip()

    def notification(self):
        notice = self.visible("#bar-notification .bar-notification")
        status = notice.get_attribute("class").split()[-1]
        message = notice.text.strip()
        notice.find_element(By.CSS_SELECTOR, ".close").click()
        self.wait.until(EC.invisibility_of_element(notice))
        return status, message
