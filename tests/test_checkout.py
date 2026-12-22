import os
import subprocess
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from secrets import token_hex
from uuid import uuid4

import allure
import pytest

from pages.checkout_page import CheckoutAddress
from pages.shopping_list_page import ShoppingItem


HTC = "htc-smartphone"
HTC_NAME = "HTC smartphone"
SPEAKER = "beats-pill-wireless-speaker"
SPEAKER_NAME = "Beats Pill Wireless Speaker"
ADDED = ("success", "The product has been added to your shopping cart")
LOCAL_PAYMENT = "Check / Money Order"
SHIPPING_OPTIONS = {name: Decimal("0.00") for name in ("Ground", "Next Day Air", "2nd Day Air")}


def assert_safe_checkout():
    script = Path(__file__).resolve().parents[1] / "scripts" / "Assert-CheckoutSafety.ps1"
    environment = {name: value for name, value in os.environ.items() if name.upper() != "PSMODULEPATH"}
    result = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)],
        capture_output=True, text=True, timeout=30, env=environment,
    )
    assert result.returncode == 0, result.stderr or result.stdout


@pytest.fixture(scope="module", autouse=True)
def checkout_safety():
    assert_safe_checkout()


def synthetic_address(order=False):
    prefix = "qa-stage6-order-" if order else "qa-stage6-"
    return CheckoutAddress("Checkout", "Synthetic", f"{prefix}{uuid4().hex}@example.invalid")


def register_customer(home, order=False):
    address = synthetic_address(order)
    password = token_hex(8)
    registration = home.open_registration()
    registration.submit(address.first_name, address.last_name, address.email, password, password)
    assert registration.success_message() == "Your registration completed"
    assert home.is_authenticated()
    return address


def filled_cart(home, slug=HTC, quantity=None):
    assert home.open_product(slug).add_to_cart(quantity) == ADDED
    return home.open_cart()


def guest_checkout(home, slug=HTC, quantity=None, order=False):
    checkout = filled_cart(home, slug, quantity).start_checkout()
    assert checkout.guest_gateway_open()
    checkout.start_as_guest()
    return checkout, synthetic_address(order)


def registered_checkout(home, slug=HTC, quantity=None, order=False):
    address = register_customer(home, order)
    checkout = filled_cart(home, slug, quantity).start_checkout()
    assert checkout.billing_open()
    return checkout, address


def reach_shipping(checkout, address):
    checkout.fill_billing(address)
    checkout.continue_billing()


def reach_confirmation(checkout, address, shipping="Ground"):
    reach_shipping(checkout, address)
    checkout.choose_shipping(shipping)
    checkout.continue_shipping()
    checkout.continue_payment()
    assert checkout.summary_payment_method() == LOCAL_PAYMENT


def place_local_order(checkout):
    assert_safe_checkout()
    completed = checkout.confirm_local_order()
    assert completed.success_message() == "Your order has been successfully processed!"
    return completed


@allure.title("TC071 | Empty cart cannot begin checkout")
def test_checkout_empty_cart(home):
    cart = home.open_cart()
    checkout = cart.open_checkout_url()
    assert checkout.is_cart()
    assert cart.quantities() == {}
    assert "your shopping cart is empty" in cart.empty_message().lower()


@allure.title("TC072 | Checkout requires acceptance of terms of service")
def test_checkout_requires_terms(home):
    cart = filled_cart(home)
    checkout = cart.start_checkout(accept_terms=False)
    assert checkout.terms_warning() == "Please accept the terms of service before the next step."
    assert checkout.is_cart()
    assert cart.quantities() == {HTC_NAME: 1}


@allure.title("TC073 | One product and accepted terms allow guest checkout")
def test_guest_checkout_start(home):
    checkout = filled_cart(home).start_checkout()
    assert checkout.guest_gateway_open()
    checkout.start_as_guest()
    assert checkout.billing_open()
    assert home.is_guest()


@allure.title("TC074 | A registered customer enters checkout with prefilled identity")
def test_registered_checkout_start(home):
    checkout, address = registered_checkout(home)
    assert checkout.billing_open()
    assert checkout.billing_identity() == (address.first_name, address.last_name, address.email)


@allure.title("TC075 | Checkout rejects an empty billing address")
def test_required_billing_fields(home):
    checkout, _ = guest_checkout(home)
    checkout.continue_billing()
    message = checkout.address_error()
    for expected in (
        "First name is required.", "Last name is required.", "Email is required.",
        "City is required", "Street address is required", "Zip / postal code is required", "Phone is required",
    ):
        assert expected in message
    assert checkout.billing_open()


@allure.title("{case_id} | Checkout rejects invalid billing address data")
@pytest.mark.parametrize(
    "case_id, invalid_field, value, expected_error",
    [
        pytest.param("TC076", "email", "invalid-email", "Wrong email", id="TC076-invalid-email"),
        pytest.param("TC077", "state", "Select state", "State / province is required.", id="TC077-missing-state"),
    ],
)
def test_invalid_billing_address(home, case_id, invalid_field, value, expected_error):
    checkout, address = guest_checkout(home)
    checkout.fill_billing(replace(address, **{invalid_field: value}))
    checkout.continue_billing()
    assert checkout.address_error() == expected_error
    assert checkout.billing_open()


@allure.title("TC078 | Billing address is reused for shipping")
def test_billing_same_shipping_address(home):
    checkout, address = guest_checkout(home)
    reach_confirmation(checkout, address)
    for summary in (checkout.summary_billing(), checkout.summary_shipping()):
        assert address.street in summary
        assert address.city in summary
        assert address.email in summary


@allure.title("TC079 | A separate delivery address is preserved in the summary")
def test_separate_shipping_address(home):
    checkout, billing = guest_checkout(home)
    shipping = replace(billing, street="456 Synthetic Avenue", city="Other Test City", zip_code="12346")
    checkout.fill_billing(billing, same_address=False)
    checkout.continue_billing()
    checkout.fill_separate_shipping(shipping)
    checkout.choose_shipping("Ground")
    checkout.continue_shipping()
    checkout.continue_payment()
    billing_summary = checkout.summary_billing()
    shipping_summary = checkout.summary_shipping()
    assert billing.street in billing_summary and billing.zip_code in billing_summary
    assert shipping.street in shipping_summary and shipping.zip_code in shipping_summary
    assert shipping.street not in billing_summary
    assert billing.street not in shipping_summary


@allure.title("TC080 | Local shipping methods show their configured rates and default")
def test_shipping_options(home):
    checkout, address = guest_checkout(home)
    reach_shipping(checkout, address)
    assert checkout.shipping_options() == SHIPPING_OPTIONS
    assert checkout.selected_shipping() == "Ground"


@allure.title("{case_id} | The chosen shipping method appears in confirmation")
@pytest.mark.parametrize(
    "case_id, method",
    [
        pytest.param("TC081", "Next Day Air", id="TC081-next-day"),
        pytest.param("TC082", "2nd Day Air", id="TC082-second-day"),
    ],
)
def test_select_shipping_method(home, case_id, method):
    checkout, address = guest_checkout(home)
    reach_confirmation(checkout, address, shipping=method)
    assert checkout.summary_shipping_method() == method
    assert checkout.summary_amount("shipping-cost") == Decimal("0.00")


@allure.title("TC083 | Single local payment method advances to offline payment instructions")
def test_offline_payment_method(home):
    checkout, address = guest_checkout(home)
    reach_shipping(checkout, address)
    checkout.choose_shipping("Ground")
    checkout.continue_shipping()
    assert checkout.payment_selection_skipped()
    assert "Mail Personal or Business Check, Cashier's Check or money order to:" in checkout.payment_info()
    checkout.continue_payment()
    assert checkout.summary_payment_method() == LOCAL_PAYMENT


@allure.title("{case_id} | Checkout confirms the speaker price at the tier boundary")
@pytest.mark.parametrize(
    "case_id, quantity, unit_price, total",
    [
        pytest.param("TC084", 1, Decimal("79.99"), Decimal("79.99"), id="TC084-single-unit"),
        pytest.param("TC085", 2, Decimal("19.00"), Decimal("38.00"), id="TC085-tier-threshold"),
    ],
)
def test_checkout_summary_price(home, case_id, quantity, unit_price, total):
    checkout, address = guest_checkout(home, SPEAKER, quantity)
    reach_confirmation(checkout, address)
    assert checkout.summary_items() == {SPEAKER_NAME: ShoppingItem(quantity, unit_price, total)}
    assert checkout.summary_amount("order-subtotal") == total == unit_price * quantity
    assert checkout.summary_amount("shipping-cost") == Decimal("0.00")
    assert checkout.summary_amount("tax-value") == Decimal("0.00")
    assert checkout.summary_amount("order-total") == total


@allure.title("TC086 | A shipping method can be revised before confirmation")
def test_checkout_revise_shipping(home):
    checkout, address = guest_checkout(home)
    reach_confirmation(checkout, address, shipping="2nd Day Air")
    assert checkout.summary_shipping_method() == "2nd Day Air"
    checkout.change_shipping()
    assert checkout.selected_shipping() == "2nd Day Air"
    checkout.choose_shipping("Ground")
    checkout.continue_shipping()
    checkout.continue_payment()
    assert checkout.summary_shipping_method() == "Ground"
    assert checkout.summary_payment_method() == LOCAL_PAYMENT
    assert checkout.summary_amount("order-total") == Decimal("245.00")


@allure.title("TC087 | Guest creates a pending local offline order and empties the cart")
def test_guest_order_completion(home):
    checkout, address = guest_checkout(home, order=True)
    reach_confirmation(checkout, address)
    completed = place_local_order(checkout)
    assert int(completed.order_number()) > 0
    details = completed.open_details()
    assert address.email in details.billing()
    assert "Payment Status: Pending" in details.payment()
    assert home.open_cart().quantities() == {}


@allure.title("TC088 | Registered customer completes a local order with a unique number")
def test_registered_order_completion(home):
    checkout, address = registered_checkout(home, order=True)
    reach_confirmation(checkout, address, shipping="Next Day Air")
    completed = place_local_order(checkout)
    number = completed.order_number()
    details = completed.open_details()
    assert details.order_number() == number
    assert address.email in details.billing()
    assert "Payment Status: Pending" in details.payment()
    assert "Shipping Method: Next Day Air" in details.shipping_method()
    assert details.total() == Decimal("245.00")


@allure.title("TC089 | Order history contains only the new customer's own order")
def test_order_history(home):
    checkout, address = registered_checkout(home, order=True)
    reach_confirmation(checkout, address)
    completed = place_local_order(checkout)
    number = completed.order_number()
    history = home.open_account().open_orders()
    assert history.order_numbers() == [number]
    details = history.open_details()
    assert details.order_number() == number
    assert address.email in details.billing()


@allure.title("TC090 | Completed offline order retains pending payment and delivery details")
def test_order_details(home):
    checkout, address = registered_checkout(home, quantity=2, order=True)
    reach_confirmation(checkout, address, shipping="2nd Day Air")
    assert checkout.summary_amount("order-total") == Decimal("490.00")
    completed = place_local_order(checkout)
    details = completed.open_details()
    assert "Order Status: Pending" in details.overview()
    assert "Payment Method: Check / Money Order" in details.payment()
    assert "Payment Status: Pending" in details.payment()
    assert "Shipping Method: 2nd Day Air" in details.shipping_method()
    assert "Shipping Status: Not yet shipped" in details.shipping_method()
    assert address.street in details.billing() and address.street in details.shipping()
    assert HTC_NAME in details.product_table()
    assert details.total() == Decimal("490.00")
