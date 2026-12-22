import re

from selenium.webdriver.common.by import By

from pages.base_page import BasePage, parse_price


class CompletedOrderPage(BasePage):
    def success_message(self):
        return self.text(".checkout-page .order-completed").splitlines()[0]

    def order_number(self):
        return re.search(r"Order number:\s*(\d+)", self.text(".order-completed"), re.IGNORECASE).group(1)

    def open_details(self):
        self.click('.order-completed a[href^="/orderdetails/"]')
        return OrderDetailsPage(self.driver, self.highlighter)


class OrderHistoryPage(BasePage):
    def order_numbers(self):
        self.visible(".order-list-page .order-item")
        return [re.search(r"Order number:\s*(\d+)", item.text, re.IGNORECASE).group(1)
                for item in self.driver.find_elements(By.CSS_SELECTOR, ".order-list-page .order-item")]

    def open_details(self):
        self.click(".order-list-page .order-item .order-details-button")
        return OrderDetailsPage(self.driver, self.highlighter)


class OrderDetailsPage(BasePage):
    ROOT = ".order-details-page"

    def order_number(self):
        return re.search(r"Order #\s*(\d+)", self.overview(), re.IGNORECASE).group(1)

    def overview(self):
        return self.text(f"{self.ROOT} .order-overview")

    def total(self):
        line = next(line for line in self.overview().splitlines() if line.startswith("Order Total:"))
        return parse_price(line.removeprefix("Order Total:").strip())

    def billing(self):
        return self.text(f"{self.ROOT} .billing-info")

    def shipping(self):
        return self.text(f"{self.ROOT} .shipping-info")

    def payment(self):
        return self.text(f"{self.ROOT} .payment-method-info")

    def shipping_method(self):
        return self.text(f"{self.ROOT} .shipping-method-info")

    def product_table(self):
        return self.text(f"{self.ROOT} .data-table")
