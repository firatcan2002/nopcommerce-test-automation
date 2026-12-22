from pages.base_page import BasePage


class RegistrationPage(BasePage):
    FIRST_NAME = "#FirstName"
    LAST_NAME = "#LastName"
    EMAIL = "#Email"
    PASSWORD = "#Password"
    CONFIRM_PASSWORD = "#ConfirmPassword"
    NEWSLETTER = '.registration-page input[name^="NewsLetterSubscriptions"][type="checkbox"]'
    REGISTER_BUTTON = "#register-button"
    SUMMARY_ERROR = ".registration-page .validation-summary-errors"
    SUCCESS = ".registration-result-page .result"

    def submit(self, first_name, last_name, email, password, confirm_password):
        self.fill(self.FIRST_NAME, first_name)
        self.fill(self.LAST_NAME, last_name)
        self.fill(self.EMAIL, email)
        self.fill(self.PASSWORD, password)
        self.fill(self.CONFIRM_PASSWORD, confirm_password)
        newsletter = self.visible(self.NEWSLETTER)
        if newsletter.is_selected():
            self.click(self.NEWSLETTER)
        self.click(self.REGISTER_BUTTON)

    def field_error(self, field_name):
        return self.text(f'.registration-page [data-valmsg-for="{field_name}"].field-validation-error')

    def summary_error(self):
        return self.text(self.SUMMARY_ERROR)

    def success_message(self):
        return self.text(self.SUCCESS)
