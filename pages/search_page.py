from pages.catalog_page import CatalogPage


class SearchPage(CatalogPage):
    WARNING = ".warning"

    def warning(self):
        return self.text(self.WARNING)
