from decimal import Decimal

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CatalogPage(BasePage):
    TITLE = ".page-title h1"
    PRODUCT_CARD = ".product-item"
    PRODUCT_NAME = ".product-title a"
    PRODUCT_PRICE = ".actual-price"
    NO_RESULTS = ".no-result"

    def title(self):
        return self.text(self.TITLE)

    def _product_cards(self):
        self.visible(self.PRODUCT_CARD)
        return self.driver.find_elements(By.CSS_SELECTOR, self.PRODUCT_CARD)

    def product_names(self):
        return [
            card.find_element(By.CSS_SELECTOR, self.PRODUCT_NAME).text.strip()
            for card in self._product_cards()
        ]

    def product_rows(self):
        products = []
        for card in self._product_cards():
            name = card.find_element(By.CSS_SELECTOR, self.PRODUCT_NAME).text.strip()
            price = card.find_element(By.CSS_SELECTOR, self.PRODUCT_PRICE).text.strip()
            products.append((name, Decimal(price.removeprefix("$").replace(",", ""))))
        return products

    def no_results_message(self):
        return self.text(self.NO_RESULTS)

    def has_products(self):
        return bool(self.driver.find_elements(By.CSS_SELECTOR, self.PRODUCT_CARD))
