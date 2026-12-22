from pages.shopping_list_page import ShoppingListPage


class WishlistPage(ShoppingListPage):
    EMPTY_MESSAGE = ".wishlist-content .no-data"
    UPDATE = ".update-wishlist-button"
    ADD_TO_CART = ".wishlist-add-to-cart-button"

    def update_quantity(self, slug, quantity):
        previous = self._replace_quantity(slug, quantity)
        self.click(self.UPDATE)
        self._wait_for_update(previous)

    def transfer_to_cart(self, slugs):
        previous = self.visible(self.TABLE)
        for slug in slugs:
            self.click(f'{self._row_selector(slug)} input[name="addtocart"]')
        self.click(self.ADD_TO_CART)
        self._wait_for_update(previous)
