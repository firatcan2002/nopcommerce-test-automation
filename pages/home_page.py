from urllib.parse import urlsplit

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from pages.cart_page import CartPage
from pages.login_page import LoginPage
from pages.product_page import ProductPage


class HomePage(BasePage):
    URL = "http://localhost:8090/"
    LOGO = ".header-logo img"
    CATEGORY_LINK = ".home-page .category-grid a"
    PRODUCT_CARD = ".home-page-product-grid .product-item"
    PRODUCT_NAME = ".product-title a"
    PRODUCT_PRICE = ".actual-price"
    MACBOOK_LINK = '.product-title a[href="/apple-macbook-pro"]'
    LOGIN_LINK = ".ico-login"
    CART_LINK = ".ico-cart"

    def open(self):
        self.driver.get(self.URL)

    def is_open(self):
        return urlsplit(self.driver.current_url).path == "/"

    def logo_width(self):
        return self.visible(self.LOGO).get_attribute("naturalWidth")

    def category_href(self):
        return self.visible(self.CATEGORY_LINK).get_attribute("href")

    def featured_products(self):
        self.visible(self.PRODUCT_CARD)
        cards = self.driver.find_elements(By.CSS_SELECTOR, self.PRODUCT_CARD)
        return [
            (
                card.find_element(By.CSS_SELECTOR, self.PRODUCT_NAME).text.strip(),
                card.find_element(By.CSS_SELECTOR, self.PRODUCT_PRICE).text.strip(),
            )
            for card in cards
        ]

    def open_macbook(self):
        link = self.visible(self.MACBOOK_LINK)
        name = link.text.strip()
        link.click()
        return name, ProductPage(self.driver, self.highlighter)

    def open_login(self):
        self.click(self.LOGIN_LINK)
        return LoginPage(self.driver, self.highlighter)

    def open_cart(self):
        self.click(self.CART_LINK)
        return CartPage(self.driver, self.highlighter)
