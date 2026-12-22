from decimal import Decimal

import allure
import pytest


CART_SUCCESS = ("success", "The product has been added to your shopping cart")
WISHLIST_SUCCESS = ("success", "The product has been added to your wishlist")
MACBOOK = "apple-macbook-pro"
ASUS = "asus-laptop"
HTC = "htc-smartphone"
SPEAKER = "beats-pill-wireless-speaker"
MACBOOK_NAME = "Apple MacBook Pro"
ASUS_NAME = "Asus Laptop"
HTC_NAME = "HTC smartphone"
SPEAKER_NAME = "Beats Pill Wireless Speaker"


def add_product(home, slug, quantity=None):
    assert home.open_product(slug).add_to_cart(quantity) == CART_SUCCESS


def add_favorite(home, slug):
    assert home.open_product(slug).add_to_wishlist() == WISHLIST_SUCCESS


@allure.title("TC046 | Add a MacBook with its default quantity")
def test_add_default_quantity(home):
    add_product(home, MACBOOK)
    assert home.open_cart().quantities() == {MACBOOK_NAME: 2}


@allure.title("TC047 | Add Asus directly from the Notebooks catalog")
def test_add_from_catalog(home):
    category = home.open_category("computers").open_subcategory("notebooks")
    assert category.add_to_cart(ASUS) == CART_SUCCESS
    assert home.open_cart().quantities() == {ASUS_NAME: 1}


@allure.title("TC048 | Add a product with an explicitly requested quantity")
def test_add_requested_quantity(home):
    add_product(home, MACBOOK, 3)
    assert home.open_cart().quantities() == {MACBOOK_NAME: 3}


@allure.title("TC049 | Adding the same product twice increases one line")
def test_add_same_product_twice(home):
    add_product(home, ASUS)
    add_product(home, ASUS)
    assert home.open_cart().quantities() == {ASUS_NAME: 2}


@allure.title("TC050 | Different products appear as separate cart lines")
def test_add_different_products(home):
    add_product(home, ASUS)
    add_product(home, HTC)
    assert home.open_cart().quantities() == {ASUS_NAME: 1, HTC_NAME: 1}


@allure.title("TC051 | A gift card with missing sender and recipient details is rejected")
def test_add_incomplete_gift_card(home):
    product = home.open_product("25-virtual-gift-card")
    assert product.add_to_cart() == (
        "error",
        "Enter valid recipient name\nEnter valid recipient email\nEnter valid sender name\nEnter valid sender email",
    )
    cart = home.open_cart()
    assert cart.quantities() == {}
    assert "your shopping cart is empty" in cart.empty_message().lower()


@allure.title("{case_id} | An out-of-range MacBook quantity is rejected")
@pytest.mark.parametrize(
    "case_id, quantity, expected_error",
    [
        pytest.param("TC052", 1, "The minimum quantity allowed for purchase is 2.", id="TC052-below-minimum"),
        pytest.param("TC056", 10001, "The maximum quantity allowed for purchase is 10000.", id="TC056-above-maximum"),
    ],
)
def test_quantity_outside_boundary(home, case_id, quantity, expected_error):
    add_product(home, MACBOOK, 3)
    cart = home.open_cart()
    before = cart.items()
    cart.update_quantity(MACBOOK, quantity)
    assert cart.quantity_error(MACBOOK) == expected_error
    assert cart.items() == before
    assert cart.quantities() == {MACBOOK_NAME: 3}


@allure.title("{case_id} | A valid MacBook boundary quantity is saved")
@pytest.mark.parametrize(
    "case_id, initial_quantity, quantity",
    [
        pytest.param("TC053", 3, 2, id="TC053-minimum"),
        pytest.param("TC054", 2, 3, id="TC054-above-minimum"),
        pytest.param("TC055", 2, 10000, id="TC055-maximum"),
    ],
)
def test_quantity_valid_boundary(home, case_id, initial_quantity, quantity):
    add_product(home, MACBOOK, initial_quantity)
    cart = home.open_cart()
    cart.update_quantity(MACBOOK, quantity)
    assert cart.quantities() == {MACBOOK_NAME: quantity}
    item = cart.items()[MACBOOK_NAME]
    assert item.unit_price == Decimal("1800.00")
    assert item.subtotal == item.unit_price * quantity


@allure.title("TC057 | Updating a cart quantity to zero removes that line")
def test_zero_quantity_removes_line(home):
    add_product(home, ASUS)
    cart = home.open_cart()
    cart.update_quantity(ASUS, 0)
    assert cart.quantities() == {}
    assert "your shopping cart is empty" in cart.empty_message().lower()


@allure.title("TC058 | Remove one product and retain the other")
def test_remove_one_item(home):
    add_product(home, ASUS)
    add_product(home, HTC)
    cart = home.open_cart()
    cart.remove(ASUS)
    assert cart.quantities() == {HTC_NAME: 1}


@allure.title("TC059 | Removing the last item empties the cart")
def test_remove_last_item(home):
    add_product(home, ASUS)
    cart = home.open_cart()
    cart.remove(ASUS)
    assert cart.quantities() == {}
    assert "your shopping cart is empty" in cart.empty_message().lower()


@allure.title("TC060 | Removing a multi-quantity line removes all its units")
def test_remove_multi_quantity_line(home):
    add_product(home, MACBOOK, 3)
    add_product(home, HTC, 2)
    cart = home.open_cart()
    assert cart.quantities() == {MACBOOK_NAME: 3, HTC_NAME: 2}
    cart.remove(MACBOOK)
    assert cart.quantities() == {HTC_NAME: 2}


@allure.title("TC061 | The single speaker price matches the product detail price")
def test_single_item_price(home):
    product = home.open_product(SPEAKER)
    assert product.price_amount() == Decimal("79.99")
    assert product.add_to_cart() == CART_SUCCESS
    cart = home.open_cart()
    item = cart.items()[SPEAKER_NAME]
    assert item.quantity == 1
    assert item.unit_price == Decimal("79.99")
    assert item.subtotal == item.unit_price * item.quantity


@allure.title("TC062 | Two speakers qualify for the tier price")
def test_tier_price_boundary(home):
    add_product(home, SPEAKER, 2)
    cart = home.open_cart()
    item = cart.items()[SPEAKER_NAME]
    assert item.quantity == 2
    assert item.unit_price == Decimal("19.00")
    assert item.subtotal == Decimal("38.00") == item.unit_price * item.quantity


@allure.title("TC063 | Cart subtotal equals the sum of different item subtotals")
def test_cart_subtotal(home):
    add_product(home, SPEAKER)
    add_product(home, HTC, 2)
    cart = home.open_cart()
    items = cart.items()
    assert cart.quantities() == {SPEAKER_NAME: 1, HTC_NAME: 2}
    assert items[SPEAKER_NAME].subtotal == Decimal("79.99")
    assert items[HTC_NAME].subtotal == Decimal("490.00")
    assert cart.subtotal() == sum((item.subtotal for item in items.values()), Decimal("0.00")) == Decimal("569.99")


@allure.title("TC064 | Cart total recalculates when a quantity qualifies for tier pricing")
def test_cart_total_after_quantity_update(home):
    add_product(home, SPEAKER)
    cart = home.open_cart()
    assert cart.total() == Decimal("79.99")
    cart.update_quantity(SPEAKER, 2)
    assert cart.quantities() == {SPEAKER_NAME: 2}
    assert cart.subtotal() == Decimal("38.00")
    assert cart.shipping() == Decimal("0.00")
    assert cart.tax() == Decimal("0.00")
    assert cart.total() == cart.subtotal() + cart.shipping() + cart.tax() == Decimal("38.00")


@allure.title("TC065 | Adding a favorite keeps the shopping cart empty")
def test_add_to_wishlist(home):
    add_favorite(home, ASUS)
    assert home.open_wishlist().quantities() == {ASUS_NAME: 1}
    assert home.open_cart().quantities() == {}


@allure.title("TC066 | Favoriting the same product twice merges quantities")
def test_duplicate_wishlist_item(home):
    add_favorite(home, ASUS)
    add_favorite(home, ASUS)
    assert home.open_wishlist().quantities() == {ASUS_NAME: 2}


@allure.title("TC067 | Update the quantity of a wishlist item")
def test_update_wishlist_quantity(home):
    add_favorite(home, ASUS)
    wishlist = home.open_wishlist()
    wishlist.update_quantity(ASUS, 3)
    assert wishlist.quantities() == {ASUS_NAME: 3}
    assert wishlist.items()[ASUS_NAME].subtotal == Decimal("4500.00")


@allure.title("TC068 | Remove one favorite and retain another")
def test_remove_wishlist_item(home):
    add_favorite(home, ASUS)
    add_favorite(home, HTC)
    wishlist = home.open_wishlist()
    wishlist.remove(ASUS)
    assert wishlist.quantities() == {HTC_NAME: 1}


@allure.title("TC069 | Transfer only the selected favorite and retain its quantity")
def test_transfer_selected_wishlist_item(home):
    add_favorite(home, ASUS)
    add_favorite(home, ASUS)
    add_favorite(home, HTC)
    wishlist = home.open_wishlist()
    assert wishlist.quantities() == {ASUS_NAME: 2, HTC_NAME: 1}
    wishlist.transfer_to_cart([ASUS])
    assert home.open_cart().quantities() == {ASUS_NAME: 2}
    assert home.open_wishlist().quantities() == {HTC_NAME: 1}


@allure.title("TC070 | Wishlist transfer requires a selected product")
def test_transfer_without_selection(home):
    add_favorite(home, ASUS)
    wishlist = home.open_wishlist()
    wishlist.transfer_to_cart([])
    assert wishlist.notification() == ("warning", "No products selected to add to cart.")
    assert wishlist.quantities() == {ASUS_NAME: 1}
    assert home.open_cart().quantities() == {}
