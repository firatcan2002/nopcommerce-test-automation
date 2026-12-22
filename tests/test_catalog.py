import allure
import pytest


NOTEBOOKS = {
    "Apple MacBook Pro": 1800,
    "Asus Laptop": 1500,
    "HP Envy 15.6-Inch Sleekbook": 1460,
    "HP Spectre XT Pro UltraBook": 1350,
    "Lenovo Thinkpad Carbon Laptop": 1360,
    "Samsung Premium Ultrabook": 1590,
}
CELL_PHONES = [
    "Apple iPhone 16 128GB",
    "HTC One Mini Blue",
    "HTC smartphone",
    "Nokia Lumia 1020",
    "Samsung Galaxy S24 256GB",
]


@pytest.fixture
def notebooks(home):
    return home.open_category("computers").open_subcategory("notebooks")


@allure.title("{case_id} | Top-level category shows its subcategories")
@pytest.mark.parametrize(
    "case_id, slug, title, subcategories",
    [
        pytest.param("TC014", "computers", "Computers", ["Desktops", "Notebooks", "Software"], id="TC014-computers"),
        pytest.param("TC015", "electronics", "Electronics", ["Camera & photo", "Cell phones", "Others"], id="TC015-electronics"),
    ],
)
def test_parent_category(home, case_id, slug, title, subcategories):
    category = home.open_category(slug)
    assert category.title() == title
    assert category.breadcrumb() == ["Home", title]
    assert sorted(category.subcategories()) == sorted(subcategories)


@allure.title("{case_id} | Subcategory shows its products and breadcrumb")
@pytest.mark.parametrize(
    "case_id, parent, parent_title, slug, title, products",
    [
        pytest.param("TC016", "computers", "Computers", "notebooks", "Notebooks", list(NOTEBOOKS), id="TC016-notebooks"),
        pytest.param("TC017", "electronics", "Electronics", "cell-phones", "Cell phones", CELL_PHONES, id="TC017-cell-phones"),
    ],
)
def test_child_category(home, case_id, parent, parent_title, slug, title, products):
    category = home.open_category(parent).open_subcategory(slug)
    assert category.title() == title
    assert category.breadcrumb() == ["Home", parent_title, title]
    assert sorted(category.product_names()) == sorted(products)


@allure.title("{case_id} | A notebook filter returns only matching products")
@pytest.mark.parametrize(
    "case_id, option, expected",
    [
        pytest.param("TC018", "attribute-manufacturer-1", ["Apple MacBook Pro"], id="TC018-apple"),
        pytest.param("TC019", "attribute-option-9", ["Apple MacBook Pro", "HP Spectre XT Pro UltraBook", "Samsung Premium Ultrabook"], id="TC019-core-i5"),
    ],
)
def test_single_filter(notebooks, case_id, option, expected):
    notebooks.toggle_filter(option)
    assert notebooks.filter_is_selected(option)
    assert sorted(notebooks.product_names()) == sorted(expected)


@allure.title("TC020 | CPU and memory filters intersect")
def test_combined_filters(notebooks):
    notebooks.toggle_filter("attribute-option-10")  # Intel Core i7
    notebooks.toggle_filter("attribute-option-12")  # 8 GB
    assert notebooks.filter_is_selected("attribute-option-10")
    assert notebooks.filter_is_selected("attribute-option-12")
    assert notebooks.product_names() == ["HP Envy 15.6-Inch Sleekbook"]


@allure.title("TC021 | Incompatible filters give no results and clearing restores matches")
def test_incompatible_filters(notebooks):
    notebooks.toggle_filter("attribute-manufacturer-1")  # Apple
    notebooks.toggle_filter("attribute-option-10")  # Intel Core i7
    assert notebooks.filter_is_selected("attribute-manufacturer-1")
    assert notebooks.filter_is_selected("attribute-option-10")
    assert notebooks.no_results_message() == "No products were found that matched your criteria."
    assert not notebooks.has_products()

    notebooks.toggle_filter("attribute-option-10")
    assert not notebooks.filter_is_selected("attribute-option-10")
    assert notebooks.filter_is_selected("attribute-manufacturer-1")
    assert notebooks.product_names() == ["Apple MacBook Pro"]


@allure.title("{case_id} | Notebooks are sorted by {order}")
@pytest.mark.parametrize(
    "case_id, order, column, descending",
    [
        pytest.param("TC022", "Name: A to Z", 0, False, id="TC022-name-ascending"),
        pytest.param("TC023", "Name: Z to A", 0, True, id="TC023-name-descending"),
        pytest.param("TC024", "Price: Low to High", 1, False, id="TC024-price-ascending"),
        pytest.param("TC025", "Price: High to Low", 1, True, id="TC025-price-descending"),
    ],
)
def test_notebook_sorting(notebooks, case_id, order, column, descending):
    notebooks.sort_by(order)
    expected = sorted(NOTEBOOKS.items(), key=lambda product: product[column], reverse=descending)
    assert notebooks.selected_sort() == order
    assert notebooks.product_rows() == expected
