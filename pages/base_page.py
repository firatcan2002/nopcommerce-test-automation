from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    def __init__(self, driver, highlighter=None):
        self.driver = driver
        self.wait = WebDriverWait(driver, 20)
        self.highlighter = highlighter

    def visible(self, selector):
        element = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, selector)),
            message=f"Expected visible element: {selector}",
        )
        if self.highlighter:
            self.highlighter.mark(self.driver, element)
        return element

    def click(self, selector):
        self.visible(selector).click()

    def fill(self, selector, value):
        field = self.visible(selector)
        field.clear()
        if value:
            field.send_keys(value)

    def text(self, selector):
        return self.visible(selector).text.strip()
