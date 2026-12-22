import secrets
import string
from dataclasses import dataclass, field, replace
from decimal import Decimal
from uuid import uuid4

import allure
import pytest

from pages.checkout_page import CheckoutAddress
from pages.login_page import LoginPage
from pages.order_page import OrderHistoryPage
from pages.shopping_list_page import ShoppingItem
from test_checkout import assert_safe_checkout, place_local_order, reach_confirmation


CART_SUCCESS = ("success", "The product has been added to your shopping cart")
LOGIN_ERROR = "Login was unsuccessful. Please correct the errors and try again.\nThe credentials provided are incorrect"


@dataclass(frozen=True)
class SyntheticUser:
    email: str
    password: str = field(repr=False)


def make_user(password_length=12, order=False):
    prefix = "qa-stage7-order-" if order else "qa-stage7-"
    alphabet = string.ascii_letters + string.digits
    password = "".join(secrets.choice(alphabet) for _ in range(password_length))
    return SyntheticUser(f"{prefix}{uuid4().hex}@example.invalid", password)


def register_user(home, user=None):
    user = user or make_user()
    registration = home.open_registration()
    registration.submit("QA", "Synthetic", user.email, user.password, user.password)
    assert registration.success_message() == "Your registration completed"
    assert home.is_authenticated()
    return user


def add_product(home, slug, quantity=None):
    assert home.open_product(slug).add_to_cart(quantity) == CART_SUCCESS


def create_order(home):
    owner = register_user(home, make_user(order=True))
    add_product(home, "htc-smartphone")
    checkout = home.open_cart().start_checkout()
    reach_confirmation(checkout, CheckoutAddress("QA", "Synthetic", owner.email))
    completed = place_local_order(checkout)
    number = completed.order_number()
    details = completed.open_details()
    assert details.order_number() == number
    assert owner.email in details.billing()
    assert "Order Status: Pending" in details.overview()
    assert "Payment Status: Pending" in details.payment()
    return details


@pytest.fixture(scope="module", autouse=True)
def safe_local_store():
    assert_safe_checkout()


@allure.title("TC091 | A whitespace-only search is rejected after trimming")
def test_whitespace_search(home):
    search = home.search("   ")
    assert search.warning() == "Search term minimum length is 3 characters"
    assert not search.has_products()


@allure.title("TC092 | A padded product search resolves the trimmed exact term")
def test_padded_product_search(home):
    search = home.search("  Apple MacBook Pro  ")
    assert search.title() == "Search"
    assert search.product_names() == ["Apple MacBook Pro"]


@allure.title("TC093 | A whitespace-only required first name is rejected")
def test_register_whitespace_first_name(home):
    user = make_user()
    registration = home.open_registration()
    registration.submit("   ", "Synthetic", user.email, user.password, user.password)
    assert registration.field_error("FirstName") == "First name is required."
    assert home.is_guest()


@allure.title("TC094 | An uppercase variant of an existing email cannot be registered")
def test_register_case_variant_duplicate(home):
    user = register_user(home)
    home.logout()
    registration = home.open_registration()
    registration.submit("QA", "Synthetic", user.email.upper(), user.password, user.password)
    assert registration.summary_error() == "The specified email already exists"
    assert home.is_guest()


@allure.title("{case_id} | A password just inside a length boundary is accepted")
@pytest.mark.parametrize(
    "case_id, length",
    [
        pytest.param("TC095", 7, id="TC095-minimum-plus-one"),
        pytest.param("TC096", 63, id="TC096-maximum-minus-one"),
    ],
)
def test_registration_inner_password_boundaries(home, case_id, length):
    user = register_user(home, make_user(length))
    assert home.open_account().email() == user.email


@allure.title("TC097 | A guest cannot access customer order history")
def test_guest_order_history_access(home):
    history = OrderHistoryPage(home.driver, home.highlighter)
    history.open()
    login = LoginPage(home.driver, home.highlighter)
    assert login.is_open()
    assert login.return_url() == "/order/history"
    assert home.is_guest()


@allure.title("TC098 | A newly registered customer has no order history")
def test_new_customer_empty_order_history(home):
    register_user(home)
    history = home.open_account().open_orders()
    assert history.empty_message() == "No orders"
    assert home.is_authenticated()


@allure.title("TC099 | A different authenticated customer cannot view a synthetic owner's order")
def test_other_customer_order_access(home):
    details = create_order(home)
    owner_path = details.path()
    home.logout()
    register_user(home)
    assert home.is_authenticated()
    details.open_path(owner_path)
    login = LoginPage(home.driver, home.highlighter)
    assert login.is_open()
    assert login.return_url() == owner_path
    assert not details.is_displayed()


@allure.title("TC100 | Incorrect current password prevents a password change")
def test_change_password_wrong_current_password(home):
    user = register_user(home)
    new_password = user.password + "Y"
    change = home.open_account().open_change_password()
    change.submit(user.password + "X", new_password, new_password)
    assert change.summary_error() == "Old password doesn't match"
    home.logout()
    home.open_login().submit(user.email, user.password)
    assert home.is_authenticated()
    assert home.open_account().email() == user.email


@allure.title("TC101 | Product detail rejects a MacBook quantity below its minimum")
def test_add_below_minimum_quantity(home):
    assert home.open_product("apple-macbook-pro").add_to_cart(1) == (
        "error", "The minimum quantity allowed for purchase is 2.",
    )
    cart = home.open_cart()
    assert cart.quantities() == {}
    assert "your shopping cart is empty" in cart.empty_message().lower()


@allure.title("TC102 | Negative cart quantity is rejected and the previous line remains")
def test_negative_cart_quantity(home):
    add_product(home, "asus-laptop")
    cart = home.open_cart()
    before = cart.items()
    cart.update_quantity("asus-laptop", -1)
    assert cart.quantity_error("asus-laptop") == "This product is required in the quantity of 0"
    assert cart.items() == before == {"Asus Laptop": ShoppingItem(1, Decimal("1500.00"), Decimal("1500.00"))}


@allure.title("{case_id} | Speaker quantity qualifies for the configured higher price tier")
@pytest.mark.parametrize(
    "case_id, quantity, unit_price, subtotal",
    [
        pytest.param("TC103", 5, Decimal("17.00"), Decimal("85.00"), id="TC103-five-unit-tier"),
        pytest.param("TC104", 10, Decimal("15.00"), Decimal("150.00"), id="TC104-ten-unit-tier"),
    ],
)
def test_higher_speaker_price_tier(home, case_id, quantity, unit_price, subtotal):
    add_product(home, "beats-pill-wireless-speaker", quantity)
    cart = home.open_cart()
    assert cart.items() == {"Beats Pill Wireless Speaker": ShoppingItem(quantity, unit_price, subtotal)}
    assert cart.subtotal() == subtotal == unit_price * quantity


@allure.title("TC105 | A changed password replaces the original credential")
def test_change_password_state_transition(home):
    user = register_user(home)
    new_password = user.password + "X"
    change = home.open_account().open_change_password()
    change.submit(user.password, new_password, new_password)
    assert change.notification() == ("success", "Password was changed")
    home.logout()
    login = home.open_login()
    login.submit(user.email, user.password)
    assert login.summary_error() == LOGIN_ERROR
    assert home.is_guest()
    login.submit(user.email, new_password)
    assert home.is_authenticated()
    assert home.open_account().email() == user.email


@allure.title("TC106 | Guest cart merges quantities with the registered cart on login")
def test_guest_cart_merges_on_login(home):
    user = register_user(home)
    add_product(home, "asus-laptop")
    assert home.open_cart().quantities() == {"Asus Laptop": 1}
    home.logout()
    add_product(home, "asus-laptop", 2)
    add_product(home, "htc-smartphone")
    assert home.open_cart().quantities() == {"Asus Laptop": 2, "HTC smartphone": 1}
    home.open_login().submit(user.email, user.password)
    assert home.is_authenticated()
    assert home.open_cart().quantities() == {"Asus Laptop": 3, "HTC smartphone": 1}


@allure.title("TC107 | Correcting an invalid billing email restores checkout progression")
def test_checkout_billing_error_recovery(home):
    user = make_user()
    address = CheckoutAddress("QA", "Synthetic", user.email)
    add_product(home, "htc-smartphone")
    checkout = home.open_cart().start_checkout()
    checkout.start_as_guest()
    checkout.fill_billing(replace(address, email="invalid-email"))
    checkout.continue_billing()
    assert checkout.address_error() == "Wrong email"
    assert checkout.billing_open()
    reach_confirmation(checkout, address)
    assert address.email in checkout.summary_billing()
    assert address.email in checkout.summary_shipping()
    assert "invalid-email" not in checkout.summary_billing()
    assert checkout.summary_amount("order-total") == Decimal("245.00")


@allure.title("TC108 | A customer can cancel their pending offline order")
def test_cancel_pending_offline_order(home):
    details = create_order(home)
    number = details.order_number()
    assert_safe_checkout()
    assert details.cancel_order() == "Are you sure?"
    assert details.order_number() == number
    assert "Order Status: Cancelled" in details.overview()
    assert "Payment Status: Pending" in details.payment()
