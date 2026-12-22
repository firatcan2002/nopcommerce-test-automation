from pages.base_page import BasePage
from pages.change_password_page import ChangePasswordPage
from pages.order_page import OrderHistoryPage


class AccountPage(BasePage):
    URL = "http://localhost:8090/customer/info"
    EMAIL = ".customer-info-page #Email"

    def open(self):
        self.driver.get(self.URL)

    def email(self):
        return self.visible(self.EMAIL).get_attribute("value")

    def open_orders(self):
        self.click('.block-account-navigation a[href="/order/history"]')
        return OrderHistoryPage(self.driver, self.highlighter)

    def open_change_password(self):
        self.click('.block-account-navigation a[href="/customer/changepassword"]')
        return ChangePasswordPage(self.driver, self.highlighter)
