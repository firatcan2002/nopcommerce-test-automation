import allure
import pytest


APPLE_PRODUCTS = ["Apple iCam", "Apple iPhone 16 128GB", "Apple MacBook Pro"]


@allure.title("{case_id} | Search returns the matching products")
@pytest.mark.parametrize(
    "case_id, query, expected",
    [
        pytest.param("TC006", "Apple MacBook Pro", ["Apple MacBook Pro"], id="TC006-exact-name"),
        pytest.param("TC007", "Laptop", ["Asus Laptop", "Lenovo Thinkpad Carbon Laptop"], id="TC007-partial-name"),
        pytest.param("TC008", "APPLE", APPLE_PRODUCTS, id="TC008-uppercase"),
        pytest.param("TC010", "app", APPLE_PRODUCTS, id="TC010-minimum-length"),
        pytest.param("TC011", "appl", APPLE_PRODUCTS, id="TC011-above-minimum"),
    ],
)
def test_search_results(home, case_id, query, expected):
    search = home.search(query)
    assert search.title() == "Search"
    assert sorted(search.product_names()) == sorted(expected)


@allure.title("TC009 | A two-character search is below the minimum")
def test_search_below_minimum(home):
    search = home.search("ap")
    assert search.warning() == "Search term minimum length is 3 characters"
    assert not search.has_products()


@allure.title("TC012 | An unknown search term returns no products")
def test_search_no_match(home):
    search = home.search("zzzzsynthetic")
    assert search.no_results_message() == "No products were found that matched your criteria."
    assert not search.has_products()


@allure.title("TC013 | An empty search prompts the guest for a keyword")
def test_search_empty(home):
    home.search("")
    assert home.search_alert_message() == "Please enter some search keyword"
    assert home.is_open()
