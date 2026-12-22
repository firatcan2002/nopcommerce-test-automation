from pages.base_page import BasePage


class ProductPage(BasePage):
    NAME = ".product-details-page .product-name h1"
    PRICE = ".product-details-page .product-price"

    def name(self):
        return self.text(self.NAME)

    def price(self):
        return self.text(self.PRICE)
