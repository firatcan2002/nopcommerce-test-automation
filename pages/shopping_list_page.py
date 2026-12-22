from dataclasses import dataclass
from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage, parse_price


@dataclass(frozen=True)
class ShoppingItem:
    quantity: int
    unit_price: Decimal
    subtotal: Decimal


class ShoppingListPage(BasePage):
    TABLE = ".cart"
    ROWS = ".cart tbody tr"
    NAME = ".product-name"
    QUANTITY = ".qty-input"
    UNIT_PRICE = ".product-unit-price"
    SUBTOTAL = ".product-subtotal"

    def _row_selector(self, slug):
        return f'{self.ROWS}:has({self.NAME}[href="/{slug}"])'

    def items(self):
        def read_items(driver):
            rows = driver.find_elements(By.CSS_SELECTOR, self.ROWS)
            if not rows:
                if EC.visibility_of_element_located((By.CSS_SELECTOR, self.EMPTY_MESSAGE))(driver):
                    return ({},)
                return False
            items = {}
            for row in rows:
                if self.highlighter:
                    self.highlighter.mark(driver, row)
                name = row.find_element(By.CSS_SELECTOR, self.NAME).text.strip()
                quantity = int(row.find_element(By.CSS_SELECTOR, self.QUANTITY).get_attribute("value"))
                unit_price = parse_price(row.find_element(By.CSS_SELECTOR, self.UNIT_PRICE).text.strip())
                subtotal = parse_price(row.find_element(By.CSS_SELECTOR, self.SUBTOTAL).text.strip())
                if name in items:
                    raise ValueError(f"Unexpected duplicate shopping-list product: {name}")
                items[name] = ShoppingItem(quantity, unit_price, subtotal)
            return (items,)

        return self.wait.until(read_items, message="Expected shopping-list rows or the empty message")[0]

    def quantities(self):
        return {name: item.quantity for name, item in self.items().items()}

    def empty_message(self):
        return self.text(self.EMPTY_MESSAGE)

    def _replace_quantity(self, slug, quantity):
        field = self.visible(f"{self._row_selector(slug)} {self.QUANTITY}")
        field.send_keys(Keys.CONTROL, "a", Keys.NULL, str(quantity), Keys.TAB)
        return field

    def _wait_for_update(self, previous):
        self.wait.until(EC.staleness_of(previous))
        self.wait.until(EC.visibility_of_any_elements_located((By.CSS_SELECTOR, f"{self.TABLE}, {self.EMPTY_MESSAGE}")))

    def remove(self, slug):
        row = self.visible(self._row_selector(slug))
        self.click(f"{self._row_selector(slug)} .remove-btn")
        self._wait_for_update(row)
