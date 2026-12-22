import re
from urllib.parse import urlsplit

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage, parse_price
from pages.shopping_list_page import ShoppingItem


class CompletedOrderPage(BasePage):
    def success_message(self):
        return self.text(".checkout-page .order-completed").splitlines()[0]

    def order_number(self):
        return re.search(r"Order number:\s*(\d+)", self.text(".order-completed"), re.IGNORECASE).group(1)

    def open_details(self):
        self.click('.order-completed a[href^="/orderdetails/"]')
        return OrderDetailsPage(self.driver, self.highlighter)


class OrderHistoryPage(BasePage):
    def open(self):
        self.driver.get("http://localhost:8090/order/history")

    def empty_message(self):
        return self.text(".order-list-page .no-data")

    def order_numbers(self):
        self.visible(".order-list-page .order-item")
        return [re.search(r"Order number:\s*(\d+)", item.text, re.IGNORECASE).group(1)
                for item in self.driver.find_elements(By.CSS_SELECTOR, ".order-list-page .order-item")]

    def open_details(self):
        self.click(".order-list-page .order-item .order-details-button")
        return OrderDetailsPage(self.driver, self.highlighter)


class OrderDetailsPage(BasePage):
    ROOT = ".order-details-page"

    def path(self):
        return urlsplit(self.driver.current_url).path

    def open_path(self, path):
        if not re.fullmatch(r"/orderdetails/\d+", path):
            raise ValueError("Expected a local order details path.")
        self.driver.get("http://localhost:8090" + path)

    def is_displayed(self):
        return any(element.is_displayed() for element in self.driver.find_elements(By.CSS_SELECTOR, self.ROOT))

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

    def items(self):
        selector = f"{self.ROOT} .section.products .data-table tbody tr"
        self.visible(selector)
        items = {}
        for row in self.driver.find_elements(By.CSS_SELECTOR, selector):
            name = row.find_element(By.CSS_SELECTOR, ".product em a").text.strip()
            quantity = int(row.find_element(By.CSS_SELECTOR, ".product-quantity").text.strip())
            price = parse_price(row.find_element(By.CSS_SELECTOR, ".product-unit-price").text.strip())
            subtotal = parse_price(row.find_element(By.CSS_SELECTOR, ".product-subtotal").text.strip())
            if name in items:
                raise ValueError(f"Unexpected duplicate order product: {name}")
            items[name] = ShoppingItem(quantity, price, subtotal)
        return items

    def cancel_order(self):
        previous = self.visible(f"{self.ROOT} .order-overview")
        self.click("#cancel_order")
        alert = self.wait.until(EC.alert_is_present())
        message = alert.text
        alert.accept()
        self.wait.until(EC.staleness_of(previous))
        self.visible(f"{self.ROOT} .order-overview")
        return message
