from urllib.parse import parse_qs, urlsplit

from pages.base_page import BasePage


class LoginPage(BasePage):
    EMAIL = ".login-page #Email"
    PASSWORD = "#Password"
    LOGIN_BUTTON = ".login-button"
    REMEMBER_ME = "#RememberMe"
    SUMMARY_ERROR = ".login-page .validation-summary-errors"
    EMAIL_ERROR = '.login-page [data-valmsg-for="Email"].field-validation-error'

    def email_is_enabled(self):
        return self.visible(self.EMAIL).is_enabled()

    def password_type(self):
        return self.visible(self.PASSWORD).get_attribute("type")

    def login_button_is_enabled(self):
        return self.visible(self.LOGIN_BUTTON).is_enabled()

    def submit(self, email, password, remember=False):
        self.fill(self.EMAIL, email)
        self.fill(self.PASSWORD, password)
        checkbox = self.visible(self.REMEMBER_ME)
        if checkbox.is_selected() != remember:
            self.click(self.REMEMBER_ME)
        self.click(self.LOGIN_BUTTON)

    def summary_error(self):
        return self.text(self.SUMMARY_ERROR)

    def email_error(self):
        return self.text(self.EMAIL_ERROR)

    def is_open(self):
        return urlsplit(self.driver.current_url).path == "/login"

    def return_url(self):
        query = parse_qs(urlsplit(self.driver.current_url).query)
        return query.get("returnUrl", [None])[0]
