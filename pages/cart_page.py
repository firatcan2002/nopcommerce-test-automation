from pages.base_page import parse_price
from pages.checkout_page import CheckoutPage
from pages.shopping_list_page import ShoppingListPage


class CartPage(ShoppingListPage):
    EMPTY_MESSAGE = ".shopping-cart-page .order-summary-content .no-data"

    def start_checkout(self, accept_terms=True):
        checkbox = self.visible("#termsofservice")
        if checkbox.is_selected() != accept_terms:
            self.click("#termsofservice")
        self.click("#checkout")
        return CheckoutPage(self.driver, self.highlighter)

    def open_checkout_url(self):
        self.driver.get("http://localhost:8090/checkout")
        return CheckoutPage(self.driver, self.highlighter)

    def update_quantity(self, slug, quantity):
        previous = self._replace_quantity(slug, quantity)
        self._wait_for_update(previous)

    def quantity_error(self, slug):
        return self.text(f"{self._row_selector(slug)} .message-error")

    def subtotal(self):
        return self._total_value("order-subtotal")

    def shipping(self):
        return self._total_value("shipping-cost")

    def tax(self):
        return self._total_value("tax-value")

    def total(self):
        return self._total_value("order-total")

    def _total_value(self, row_class):
        return parse_price(self.text(f".cart-total .{row_class} .value-summary"))
