# Requirements traceability matrix

| Requirement | Test | Function | Expected behavior |
| --- | --- | --- | --- |
| HOME-01 | TC001 | test_homepage | Root page displays the logo and a linked category |
| LIST-01 | TC002 | test_products | Multiple featured products have visible names and prices |
| DETAIL-01 | TC003 | test_product_details | Selecting Apple MacBook Pro opens its matching heading and a price |
| AUTH-01 | TC004 | test_login_page | Login offers email, masked password and an enabled submit button |
| CART-01 | TC005 | test_cart_page | A new guest sees the empty cart message |
| SEARCH-01 | TC006–TC008, TC010–TC011 | test_search_results | Exact, partial, uppercase and valid boundary searches return matching products |
| SEARCH-02 | TC009 | test_search_below_minimum | A two-character query displays minimum-length validation |
| SEARCH-03 | TC012–TC013 | test_search_no_match, test_search_empty | Unknown and empty queries display their corresponding feedback |
| CATEGORY-01 | TC014–TC015 | test_parent_category | Parent category names, breadcrumbs and subcategories match the catalog |
| CATEGORY-02 | TC016–TC017 | test_child_category | Child category names, breadcrumbs and products match the catalog |
| FILTER-01 | TC018–TC019 | test_single_filter | Manufacturer and processor filters return matching products |
| FILTER-02 | TC020–TC021 | test_combined_filters, test_incompatible_filters | Combined filters intersect and clearing an incompatible selection restores results |
| SORT-01 | TC022–TC025 | test_notebook_sorting | Product names and numeric prices sort in both directions |
| REGISTER-01 | TC026–TC029 | test_register_valid_boundary, test_register_invalid_boundary | Registration accepts the password limits and rejects adjacent invalid lengths |
| REGISTER-02 | TC030–TC033 | test_register_invalid_email, test_register_required_fields, test_register_password_mismatch, test_register_duplicate_email | Registration validates email, required fields, confirmation and uniqueness |
| LOGIN-01 | TC034–TC035 | test_login_valid | Correct credentials work with the original or uppercase email |
| LOGIN-02 | TC036–TC040 | test_login_invalid_password, test_login_unknown_email, test_login_email_validation | Invalid and empty credentials produce validation and preserve guest status |
| LOGIN-03 | TC041 | test_login_after_failure | Correct credentials succeed after an unsuccessful attempt |
| SESSION-01 | TC042 | test_session_navigation | Authentication persists through storefront and account navigation |
| SESSION-02 | TC043–TC044 | test_logout, test_account_access_after_logout | Logout clears authentication and protected account access redirects to login |
| SESSION-03 | TC045 | test_remember_me | Remember me creates an authentication cookie with a future expiry |
| CART-02 | TC046 | test_add_default_quantity | The default MacBook quantity of two is added |
| CART-03 | TC047 | test_add_from_catalog | An Asus notebook is added directly from the catalog |
| CART-04 | TC048 | test_add_requested_quantity | The requested product detail quantity is added |
| CART-05 | TC049 | test_add_same_product_twice | Repeated additions merge into the existing product line |
| CART-06 | TC050 | test_add_different_products | Distinct products retain separate lines |
| CART-07 | TC051 | test_add_incomplete_gift_card | Missing gift-card sender and recipient details prevent addition |
| CART-08 | TC052–TC056 | test_quantity_outside_boundary, test_quantity_valid_boundary | Cart updates enforce the MacBook quantity boundaries of 2 and 10,000 |
| CART-09 | TC057 | test_zero_quantity_removes_line | Setting quantity to zero removes the line |
| CART-10 | TC058 | test_remove_one_item | Removing one item retains the other |
| CART-11 | TC059 | test_remove_last_item | Removing the last item empties the cart |
| CART-12 | TC060 | test_remove_multi_quantity_line | Removing a multi-unit line removes all its units and preserves other quantities |
| PRICE-01 | TC061 | test_single_item_price | One speaker matches its $79.99 product price and line subtotal |
| PRICE-02 | TC062 | test_tier_price_boundary | Two speakers qualify for the $19.00 unit price |
| PRICE-03 | TC063 | test_cart_subtotal | The subtotal is the sum of distinct line subtotals |
| PRICE-04 | TC064 | test_cart_total_after_quantity_update | The total recalculates after a quantity change qualifies for tier pricing |
| WISH-01 | TC065 | test_add_to_wishlist | Adding a favorite preserves an empty cart |
| WISH-02 | TC066 | test_duplicate_wishlist_item | Repeated favoriting merges quantities |
| WISH-03 | TC067 | test_update_wishlist_quantity | Updating a favorite recalculates its line subtotal |
| WISH-04 | TC068 | test_remove_wishlist_item | Removing one favorite retains the other |
| WISH-05 | TC069 | test_transfer_selected_wishlist_item | Only selected items transfer with their original quantity |
| WISH-06 | TC070 | test_transfer_without_selection | An empty selection displays a warning and preserves the wishlist and cart |

The 70 black-box checks cover storefront, catalog, authentication, cart and wishlist workflows. Each test's steps, expected results and execution status are recorded in [TEST_CASES.md](TEST_CASES.md).
