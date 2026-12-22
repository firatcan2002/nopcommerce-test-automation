from urllib.parse import urlsplit

import allure
import pytest
from selenium.webdriver.common.by import By

pytestmark = pytest.mark.smoke


@allure.title("TC001 | Guest opens the storefront")
def test_homepage(home, visible):
    assert urlsplit(home.current_url).path == "/"
    assert visible(".header-logo img").get_attribute("naturalWidth") != "0"
    assert visible(".home-page .category-grid a").get_attribute("href")


@allure.title("TC002 | Featured products display names and prices")
def test_products(home, visible):
    selector = ".home-page-product-grid .product-item"
    visible(selector)
    cards = home.find_elements(By.CSS_SELECTOR, selector)
    assert len(cards) >= 2
    for card in cards:
        assert card.find_element(By.CSS_SELECTOR, ".product-title a").text.strip()
        assert card.find_element(By.CSS_SELECTOR, ".actual-price").text.strip()


@allure.title("TC003 | Selected product opens with the matching title")
def test_product_details(home, visible):
    link = visible('.product-title a[href="/apple-macbook-pro"]')
    name = link.text.strip()
    assert name == "Apple MacBook Pro"
    link.click()
    assert visible(".product-details-page .product-name h1").text.strip() == name
    assert visible(".product-details-page .product-price").text.strip()


@allure.title("TC004 | Guest can reach the login form")
def test_login_page(home, visible):
    visible(".ico-login").click()
    assert visible(".login-page #Email").is_enabled()
    assert visible("#Password").get_attribute("type") == "password"
    assert visible(".login-button").is_enabled()


@allure.title("TC005 | A new guest opens an empty cart")
def test_cart_page(home, visible):
    visible(".ico-cart").click()
    empty = visible(".shopping-cart-page .order-summary-content .no-data")
    assert "your shopping cart is empty" in empty.text.lower()
