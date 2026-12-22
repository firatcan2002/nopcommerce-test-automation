from urllib.parse import urlsplit

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.account_page import AccountPage
from pages.base_page import BasePage
from pages.cart_page import CartPage
from pages.category_page import CategoryPage
from pages.login_page import LoginPage
from pages.product_page import ProductPage
from pages.registration_page import RegistrationPage
from pages.search_page import SearchPage
from pages.wishlist_page import WishlistPage


class HomePage(BasePage):
    URL = "http://localhost:8090/"
    LOGO = ".header-logo img"
    CATEGORY_LINK = ".home-page .category-grid a"
    PRODUCT_CARD = ".home-page-product-grid .product-item"
    PRODUCT_NAME = ".product-title a"
    PRODUCT_PRICE = ".actual-price"
    MACBOOK_LINK = '.product-title a[href="/apple-macbook-pro"]'
    LOGIN_LINK = ".ico-login"
    REGISTER_LINK = ".ico-register"
    ACCOUNT_LINK = ".ico-account"
    LOGOUT_LINK = ".ico-logout"
    AUTH_COOKIE = ".Nop.Authentication"
    CART_LINK = ".ico-cart"
    WISHLIST_LINK = ".ico-wishlist"
    SEARCH_INPUT = "#small-searchterms"
    SEARCH_BUTTON = "#small-search-box-form button[type='submit']"

    def open(self):
        self.driver.get(self.URL)

    def is_open(self):
        return urlsplit(self.driver.current_url).path == "/"

    def logo_width(self):
        self.visible(self.LOGO)

        def loaded_width(driver):
            logo = driver.find_element(By.CSS_SELECTOR, self.LOGO)
            return logo.get_property("naturalWidth") if logo.get_property("complete") else False

        return self.wait.until(loaded_width, message="Expected a successfully loaded storefront logo")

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
        self.click(self.MACBOOK_LINK)
        return name, ProductPage(self.driver, self.highlighter)

    def open_login(self):
        self.click(self.LOGIN_LINK)
        return LoginPage(self.driver, self.highlighter)

    def open_registration(self):
        self.click(self.REGISTER_LINK)
        return RegistrationPage(self.driver, self.highlighter)

    def open_account(self):
        self.click(self.ACCOUNT_LINK)
        return AccountPage(self.driver, self.highlighter)

    def logout(self):
        self.click(self.LOGOUT_LINK)

    def is_authenticated(self):
        self.visible(self.ACCOUNT_LINK)
        self.visible(self.LOGOUT_LINK)
        return not self.driver.find_elements(By.CSS_SELECTOR, self.LOGIN_LINK)

    def is_guest(self):
        self.visible(self.LOGIN_LINK)
        self.visible(self.REGISTER_LINK)
        return not self.driver.find_elements(By.CSS_SELECTOR, self.LOGOUT_LINK)

    def has_authentication_cookie(self):
        return self.driver.get_cookie(self.AUTH_COOKIE) is not None

    def authentication_cookie_expiry(self):
        cookie = self.driver.get_cookie(self.AUTH_COOKIE)
        return cookie.get("expiry") if cookie else None

    def open_cart(self):
        self.click(self.CART_LINK)
        return CartPage(self.driver, self.highlighter)

    def open_wishlist(self):
        self.click(self.WISHLIST_LINK)
        return WishlistPage(self.driver, self.highlighter)

    def open_product(self, slug):
        self.driver.get(self.URL + slug)
        return ProductPage(self.driver, self.highlighter)

    def search(self, query):
        self.fill(self.SEARCH_INPUT, query)
        self.click(self.SEARCH_BUTTON)
        return SearchPage(self.driver, self.highlighter)

    def search_alert_message(self):
        alert = self.wait.until(EC.alert_is_present())
        message = alert.text
        alert.accept()
        return message

    def open_category(self, slug):
        self.click(f'.header-menu a[href="/{slug}"]')
        return CategoryPage(self.driver, self.highlighter)
