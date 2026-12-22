from pages.base_page import BasePage


class CartPage(BasePage):
    EMPTY_MESSAGE = ".shopping-cart-page .order-summary-content .no-data"

    def empty_message(self):
        return self.text(self.EMPTY_MESSAGE)
