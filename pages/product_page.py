from pages.base_page import BasePage, parse_price


class ProductPage(BasePage):
    NAME = ".product-details-page .product-name h1"
    PRICE = ".product-details-page .product-price"
    QUANTITY = ".add-to-cart .qty-input"
    ADD_TO_CART = ".add-to-cart-button"
    ADD_TO_WISHLIST = ".add-to-wishlist-button"

    def name(self):
        return self.text(self.NAME)

    def price(self):
        return self.text(self.PRICE)

    def price_amount(self):
        return parse_price(self.price())

    def add_to_cart(self, quantity=None):
        if quantity is not None:
            self.fill(self.QUANTITY, str(quantity))
        self.click(self.ADD_TO_CART)
        return self.notification()

    def add_to_wishlist(self):
        self.click(self.ADD_TO_WISHLIST)
        return self.notification()
