from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from pages.catalog_page import CatalogPage


class CategoryPage(CatalogPage):
    SUBCATEGORY_LINK = ".sub-category-item .title a"
    BREADCRUMB = ".breadcrumb li a, .breadcrumb li .current-item"
    RESULTS = ".products-wrapper > .product-grid, .products-wrapper > .product-list, .products-wrapper > .no-result"
    LOADER = ".ajax-products-busy"
    SORT_SELECT = "#products-orderby"

    def subcategories(self):
        self.visible(self.SUBCATEGORY_LINK)
        return [link.text.strip() for link in self.driver.find_elements(By.CSS_SELECTOR, self.SUBCATEGORY_LINK)]

    def breadcrumb(self):
        self.visible(".breadcrumb")
        return [item.text.strip() for item in self.driver.find_elements(By.CSS_SELECTOR, self.BREADCRUMB)]

    def open_subcategory(self, slug):
        self.click(f'{self.SUBCATEGORY_LINK}[href="/{slug}"]')
        return CategoryPage(self.driver, self.highlighter)

    def add_to_cart(self, slug):
        self.click(f'.product-item:has(.product-title a[href="/{slug}"]) .product-box-add-to-cart-button')
        return self.notification()

    def _current_results(self):
        return self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, self.RESULTS)))

    def _wait_for_refresh(self, previous_results):
        self.wait.until(EC.staleness_of(previous_results))
        self.wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, self.LOADER)))
        self._current_results()

    def toggle_filter(self, option_id):
        previous_results = self._current_results()
        self.click(f'label[for="{option_id}"]')
        self._wait_for_refresh(previous_results)

    def filter_is_selected(self, option_id):
        return self.visible(f'input[id="{option_id}"]').is_selected()

    def sort_by(self, order):
        previous_results = self._current_results()
        Select(self.visible(self.SORT_SELECT)).select_by_visible_text(order)
        self._wait_for_refresh(previous_results)

    def selected_sort(self):
        return Select(self.visible(self.SORT_SELECT)).first_selected_option.text.strip()
