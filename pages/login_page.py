from pages.base_page import BasePage


class LoginPage(BasePage):
    EMAIL = ".login-page #Email"
    PASSWORD = "#Password"
    LOGIN_BUTTON = ".login-button"

    def email_is_enabled(self):
        return self.visible(self.EMAIL).is_enabled()

    def password_type(self):
        return self.visible(self.PASSWORD).get_attribute("type")

    def login_button_is_enabled(self):
        return self.visible(self.LOGIN_BUTTON).is_enabled()
