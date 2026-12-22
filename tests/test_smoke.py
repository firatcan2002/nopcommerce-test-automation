import allure
import pytest

pytestmark = pytest.mark.smoke


@allure.title("TC001 | Guest opens the storefront")
def test_homepage(home):
    assert home.is_open()
    assert home.logo_width() != "0"
    assert home.category_href()


@allure.title("TC002 | Featured products display names and prices")
def test_products(home):
    products = home.featured_products()
    assert len(products) >= 2
    for name, price in products:
        assert name
        assert price


@allure.title("TC003 | Selected product opens with the matching title")
def test_product_details(home):
    name, product = home.open_macbook()
    assert name == "Apple MacBook Pro"
    assert product.name() == name
    assert product.price()


@allure.title("TC004 | Guest can reach the login form")
def test_login_page(home):
    login = home.open_login()
    assert login.email_is_enabled()
    assert login.password_type() == "password"
    assert login.login_button_is_enabled()


@allure.title("TC005 | A new guest opens an empty cart")
def test_cart_page(home):
    cart = home.open_cart()
    assert "your shopping cart is empty" in cart.empty_message().lower()
