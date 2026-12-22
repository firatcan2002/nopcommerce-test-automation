from pages.base_page import BasePage


class ChangePasswordPage(BasePage):
    OLD_PASSWORD = ".change-password-page #OldPassword"
    NEW_PASSWORD = ".change-password-page #NewPassword"
    CONFIRM_PASSWORD = ".change-password-page #ConfirmNewPassword"
    SUBMIT = ".change-password-button"
    ERROR = ".change-password-page .validation-summary-errors"

    def submit(self, old_password, new_password, confirmation):
        self.fill(self.OLD_PASSWORD, old_password)
        self.fill(self.NEW_PASSWORD, new_password)
        self.fill(self.CONFIRM_PASSWORD, confirmation)
        self.click(self.SUBMIT)

    def summary_error(self):
        return self.text(self.ERROR)
