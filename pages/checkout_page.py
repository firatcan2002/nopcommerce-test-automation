from dataclasses import dataclass
from urllib.parse import urlsplit

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage, parse_price
from pages.order_page import CompletedOrderPage
from pages.shopping_list_page import ShoppingItem


@dataclass(frozen=True)
class CheckoutAddress:
    first_name: str
    last_name: str
    email: str
    street: str = "123 Synthetic Street"
    city: str = "Test City"
    zip_code: str = "12345"
    phone: str = "2025550100"
    country: str = "United States of America"
    state: str = "New York"


class CheckoutPage(BasePage):
    BILLING = "#checkout-step-billing"
    SHIPPING = "#checkout-step-shipping"
    SHIPPING_METHOD = "#checkout-step-shipping-method"
    PAYMENT_METHOD = "#checkout-step-payment-method"
    PAYMENT_INFO = "#checkout-step-payment-info"
    CONFIRM = "#checkout-step-confirm-order"
    LOCAL_PAYMENT = "Check / Money Order"

    def is_cart(self):
        return urlsplit(self.driver.current_url).path == "/cart"

    def terms_warning(self):
        return self.text("#terms-of-service-warning-box")

    def guest_gateway_open(self):
        self.visible(".checkout-as-guest-button")
        return urlsplit(self.driver.current_url).path == "/login/checkoutasguest"

    def start_as_guest(self):
        self.click(".checkout-as-guest-button")
        self.visible(self.BILLING)

    def billing_open(self):
        return self.visible(self.BILLING).is_displayed()

    def billing_identity(self):
        return tuple(self.visible(f"#BillingNewAddress_{field}").get_attribute("value") for field in ("FirstName", "LastName", "Email"))

    def _fill_address(self, prefix, address):
        fields = {
            "FirstName": address.first_name,
            "LastName": address.last_name,
            "Email": address.email,
            "City": address.city,
            "Address1": address.street,
            "ZipPostalCode": address.zip_code,
            "PhoneNumber": address.phone,
        }
        for field, value in fields.items():
            self.fill(f"#{prefix}NewAddress_{field}", value)
        Select(self.visible(f"#{prefix}NewAddress_CountryId")).select_by_visible_text(address.country)
        state_selector = f"#{prefix}NewAddress_StateProvinceId"
        self.wait.until(lambda driver: any(option.text == address.state for option in Select(driver.find_element(By.CSS_SELECTOR, state_selector)).options))
        Select(self.visible(state_selector)).select_by_visible_text(address.state)

    def fill_billing(self, address, same_address=True):
        self._fill_address("Billing", address)
        checkbox = self.visible("#ShipToSameAddress")
        if checkbox.is_selected() != same_address:
            self.click("#ShipToSameAddress")

    def continue_billing(self):
        self.click("#billing-buttons-container .new-address-next-step-button")

    def address_error(self):
        alert = self.wait.until(EC.alert_is_present())
        message = alert.text
        alert.accept()
        return message

    def fill_separate_shipping(self, address):
        self.visible(self.SHIPPING)
        Select(self.visible("#shipping-address-select")).select_by_visible_text("New Address")
        self._fill_address("Shipping", address)
        self.click("#shipping-buttons-container .new-address-next-step-button")

    def shipping_options(self):
        self.visible(self.SHIPPING_METHOD)
        options = {}
        for label in self.driver.find_elements(By.CSS_SELECTOR, f'{self.SHIPPING_METHOD} label[for^="shippingoption_"]'):
            name, price = label.text.rsplit(" (", 1)
            options[name] = parse_price(price.removesuffix(")"))
        return options

    def choose_shipping(self, name):
        self.click(f'{self.SHIPPING_METHOD} input[value^="{name}___"]')

    def selected_shipping(self):
        return self.visible(f'{self.SHIPPING_METHOD} input[name="shippingoption"]:checked').get_attribute("value").split("___")[0]

    def continue_shipping(self):
        self.click("#shipping-method-buttons-container .shipping-method-next-step-button")
        self.visible(self.PAYMENT_INFO)

    def payment_selection_skipped(self):
        self.visible(self.PAYMENT_INFO)
        return not any(element.is_displayed() for element in self.driver.find_elements(By.CSS_SELECTOR, self.PAYMENT_METHOD))

    def payment_info(self):
        return self.text(self.PAYMENT_INFO)

    def continue_payment(self):
        self.click("#payment-info-buttons-container .payment-info-next-step-button")
        self.visible(self.CONFIRM)

    def change_shipping(self):
        self.click("#opc-shipping_method .step-title")
        self.visible(self.SHIPPING_METHOD)

    def summary_billing(self):
        return self.text(f"{self.CONFIRM} .billing-info")

    def summary_shipping(self):
        return self.text(f"{self.CONFIRM} .shipping-info")

    def summary_shipping_method(self):
        return self.text(f"{self.CONFIRM} .shipping-method-info").splitlines()[-1].removeprefix("Shipping Method: ")

    def summary_payment_method(self):
        return self.text(f"{self.CONFIRM} .payment-method-info").splitlines()[-1].removeprefix("Payment Method: ")

    def summary_items(self):
        self.visible(f"{self.CONFIRM} .cart")
        items = {}
        for row in self.driver.find_elements(By.CSS_SELECTOR, f"{self.CONFIRM} .cart tbody tr"):
            name = row.find_element(By.CSS_SELECTOR, ".product-name").text.strip()
            quantity = int(row.find_element(By.CSS_SELECTOR, ".product-quantity").text.strip())
            price = parse_price(row.find_element(By.CSS_SELECTOR, ".product-unit-price").text.strip())
            subtotal = parse_price(row.find_element(By.CSS_SELECTOR, ".product-subtotal").text.strip())
            if name in items:
                raise ValueError(f"Unexpected duplicate checkout product: {name}")
            items[name] = ShoppingItem(quantity, price, subtotal)
        return items

    def summary_amount(self, row_class):
        return parse_price(self.text(f"{self.CONFIRM} .cart-total .{row_class} .value-summary"))

    def confirm_local_order(self):
        if urlsplit(self.driver.current_url).netloc != "localhost:8090" or self.summary_payment_method() != self.LOCAL_PAYMENT:
            raise RuntimeError("Confirmation requires the local Check / Money Order checkout.")
        self.click("#confirm-order-buttons-container .confirm-order-next-step-button")
        return CompletedOrderPage(self.driver, self.highlighter)
