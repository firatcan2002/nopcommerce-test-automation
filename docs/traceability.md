# Requirements traceability matrix

## Requirement provenance

These are project-level criteria for a specific local nopCommerce installation. A separate stakeholder-approved product specification was unavailable. Functional criteria were documented from project scenarios and observed application behavior, then refined during review. The matrix provides traceability for these criteria without claiming complete nopCommerce requirements coverage.

| Source | Evidence |
| --- | --- |
| CFG — configuration | Read-only local database settings for search, registration, quantities, checkout, shipping and payment. See [installation](installation.md) and the Stage 3–7 findings in [PROGRESS](PROGRESS.md). |
| DATA — fixture data | Local English sample catalog, attributes and pricing documented in [TEST_CASES](TEST_CASES.md) and [installation](installation.md). |
| AC — project acceptance criterion | Project-level functional outcome described in [TEST_CASES](TEST_CASES.md). These criteria are derived scenario expectations, without independent stakeholder sign-off. |

The final column identifies version-specific implementation behavior recorded as a regression baseline. Exact messages, selectors, redirects and cookie representation can change even when the underlying criterion still holds. Observed behavior may also contain a defect.

**TC102 (CART-14)** is a concrete example. Preserving the original cart line after a negative quantity is the project acceptance criterion. The message `This product is required in the quantity of 0` is an observed local regression baseline, without an independently established business requirement. It remains a potential usability issue.

## Traceability

| Requirement | Test | Function | Expected behavior | Criterion source | Observed UI regression baseline |
| --- | --- | --- | --- | --- | --- |
| HOME-01 | TC001 | test_homepage | Root page displays a loaded logo with positive natural width and a linked category | AC — project scenario acceptance criterion | Default storefront, fields and visible labels |
| LIST-01 | TC002 | test_products | Multiple featured products have visible names and prices | DATA — local English sample catalog and pricing | Default storefront, fields and visible labels |
| DETAIL-01 | TC003 | test_product_details | Selecting Apple MacBook Pro opens its matching heading and a price | DATA — local English sample catalog and pricing | Default storefront, fields and visible labels |
| AUTH-01 | TC004 | test_login_page | Login offers email, masked password and an enabled submit button | AC — project scenario acceptance criterion | Default storefront, fields and visible labels |
| CART-01 | TC005 | test_cart_page | A new guest sees the empty cart message | AC — project scenario acceptance criterion | Default storefront, fields and visible labels |
| SEARCH-01 | TC006–TC008, TC010–TC011 | test_search_results | Exact, partial, uppercase and valid boundary searches return matching products | CFG — Search minimum 3; English catalog | Search matching, whitespace handling and validation feedback |
| SEARCH-02 | TC009 | test_search_below_minimum | A two-character query displays minimum-length validation | CFG — Search minimum 3 | Search matching, whitespace handling and validation feedback |
| SEARCH-03 | TC012–TC013 | test_search_no_match, test_search_empty | Unknown and empty queries display their corresponding feedback | AC — project scenario acceptance criterion | Search matching, whitespace handling and validation feedback |
| CATEGORY-01 | TC014–TC015 | test_parent_category | Parent category names, breadcrumbs and subcategories match the catalog | DATA — local English sample catalog and pricing | Default category rendering, filter IDs and sorting options |
| CATEGORY-02 | TC016–TC017 | test_child_category | Child category names, breadcrumbs and products match the catalog | DATA — local English sample catalog and pricing | Default category rendering, filter IDs and sorting options |
| FILTER-01 | TC018–TC019 | test_single_filter | Manufacturer and processor filters return matching products | DATA — local English sample catalog and pricing | Default category rendering, filter IDs and sorting options |
| FILTER-02 | TC020–TC021 | test_combined_filters, test_incompatible_filters | Combined filters intersect and clearing an incompatible selection restores results | DATA — local English sample catalog and pricing | Default category rendering, filter IDs and sorting options |
| SORT-01 | TC022–TC025 | test_notebook_sorting | Product names and numeric prices sort in both directions | DATA — local English sample catalog and pricing | Default category rendering, filter IDs and sorting options |
| REGISTER-01 | TC026–TC029 | test_register_valid_boundary, test_register_invalid_boundary | Registration accepts the password limits and rejects adjacent invalid lengths | CFG — Password length 6–64 | Exact validation wording, confirmation and case-variant handling |
| REGISTER-02 | TC030–TC033 | test_register_invalid_email, test_register_required_fields, test_register_password_mismatch, test_register_duplicate_email | Registration validates email, required fields, an isolated missing password, confirmation and email uniqueness | AC — project scenario acceptance criterion | Exact validation wording, confirmation and case-variant handling |
| LOGIN-01 | TC034–TC035 | test_login_valid | Correct credentials work with the original or uppercase email | AC — project scenario acceptance criterion | Exact validation wording, confirmation and case-variant handling |
| LOGIN-02 | TC036–TC040 | test_login_invalid_password, test_login_unknown_email, test_login_email_validation | Invalid and empty credentials produce validation and preserve guest status | AC — project scenario acceptance criterion | Exact validation wording, confirmation and case-variant handling |
| LOGIN-03 | TC041 | test_login_after_failure | Correct credentials succeed after an unsuccessful attempt | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| SESSION-01 | TC042 | test_session_navigation | Authentication persists through storefront and account navigation | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| SESSION-02 | TC043–TC044 | test_logout, test_account_access_after_logout | Logout clears authentication and protected account access redirects to login | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| SESSION-03 | TC045 | test_remember_me | Remember me creates an authentication cookie with a future expiry | AC — project scenario acceptance criterion | Cookie presentation and future expiry |
| CART-02 | TC046 | test_add_default_quantity | The default MacBook quantity of two is added | CFG — MacBook minimum quantity 2 | Default quantity or notification behavior |
| CART-03 | TC047 | test_add_from_catalog | An Asus notebook is added directly from the catalog | DATA — local English sample catalog and pricing | Default quantity or notification behavior |
| CART-04 | TC048 | test_add_requested_quantity | The requested product detail quantity is added | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| CART-05 | TC049 | test_add_same_product_twice | Repeated additions merge into the existing product line | AC — project scenario acceptance criterion | Local merge and transfer semantics |
| CART-06 | TC050 | test_add_different_products | Distinct products retain separate lines | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| CART-07 | TC051 | test_add_incomplete_gift_card | Missing gift-card sender and recipient details prevent addition | AC — project scenario acceptance criterion | Default quantity or notification behavior |
| CART-08 | TC052–TC056 | test_quantity_outside_boundary, test_quantity_valid_boundary | Cart updates enforce the MacBook quantity boundaries of 2 and 10,000 | CFG — MacBook quantity 2–10,000 | Default quantity or notification behavior |
| CART-09 | TC057 | test_zero_quantity_removes_line | Setting quantity to zero removes the line | AC — project scenario acceptance criterion | Zero quantity removes row |
| CART-10 | TC058 | test_remove_one_item | Removing one item retains the other | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| CART-11 | TC059 | test_remove_last_item | Removing the last item empties the cart | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| CART-12 | TC060 | test_remove_multi_quantity_line | Removing a multi-unit line removes all its units and preserves other quantities | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| PRICE-01 | TC061 | test_single_item_price | One speaker matches its $79.99 product price and line subtotal | DATA — local English sample catalog and pricing | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| PRICE-02 | TC062 | test_tier_price_boundary | Two speakers qualify for the $19.00 unit price | DATA — local English sample catalog and pricing | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| PRICE-03 | TC063 | test_cart_subtotal | The subtotal is the sum of distinct line subtotals | DATA — local English sample catalog and pricing | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| PRICE-04 | TC064 | test_cart_total_after_quantity_update | The total recalculates after a quantity change qualifies for tier pricing | DATA — local English sample catalog and pricing | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| WISH-01 | TC065 | test_add_to_wishlist | Adding a favorite preserves an empty cart | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| WISH-02 | TC066 | test_duplicate_wishlist_item | Repeated favoriting merges quantities | AC — project scenario acceptance criterion | Local merge and transfer semantics |
| WISH-03 | TC067 | test_update_wishlist_quantity | Updating a favorite recalculates its line subtotal | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| WISH-04 | TC068 | test_remove_wishlist_item | Removing one favorite retains the other | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| WISH-05 | TC069 | test_transfer_selected_wishlist_item | Only selected items transfer with their original quantity | AC — project scenario acceptance criterion | Local merge and transfer semantics |
| WISH-06 | TC070 | test_transfer_without_selection | An empty selection displays a warning and preserves the wishlist and cart | AC — project scenario acceptance criterion | Empty-selection warning |
| CHECKOUT-01 | TC071 | test_checkout_empty_cart | Empty cart redirects checkout to the cart page | AC — project scenario acceptance criterion | Redirect and billing presentation |
| CHECKOUT-02 | TC072 | test_checkout_requires_terms | Checkout requires terms-of-service acceptance | CFG — Cart terms acceptance enabled | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| CHECKOUT-03 | TC073–TC074 | test_guest_checkout_start, test_registered_checkout_start | Guest and registered entry paths reach billing with their expected identity state | CFG — Anonymous and one-page checkout enabled | Redirect and billing presentation |
| ADDRESS-01 | TC075–TC077 | test_required_billing_fields, test_invalid_billing_address | Missing and invalid billing data are rejected | AC — project scenario acceptance criterion | Address validation feedback and recovery |
| ADDRESS-02 | TC078–TC079 | test_billing_same_shipping_address, test_separate_shipping_address | Same and distinct billing/shipping addresses are preserved in the summary | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| SHIP-01 | TC080 | test_shipping_options | The configured local shipping options and rates are displayed | CFG — Fixed-rate shipping configuration | Displayed shipping method names and rates |
| SHIP-02 | TC081–TC082 | test_select_shipping_method | The two alternate shipping options appear in confirmation | CFG — Local shipping configuration | Displayed shipping method names and rates |
| PAYMENT-01 | TC083 | test_offline_payment_method | The sole offline payment method advances to Check / Money Order instructions | CFG — Sole enabled offline payment method | Selection step bypass and offline payment instructions |
| CONFIRM-01 | TC084–TC085 | test_checkout_summary_price | Confirmation preserves single-unit and tier-price totals using Decimal | DATA — local English sample catalog and pricing | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| CONFIRM-02 | TC086 | test_checkout_revise_shipping | Shipping can be revised before confirmation and the summary updates | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| ORDER-01 | TC087–TC088 | test_guest_order_completion, test_registered_order_completion | A guest and registered customer can each create an offline order with a positive matching confirmation and detail number, Pending order status and Pending payment status | CFG — Offline payment configuration; project order criteria | Recorded UI status labels and confirmation |
| ORDER-02 | TC089 | test_order_history | The new registered customer's order history contains their own order | AC — project scenario acceptance criterion | Empty order history or new customer's order list |
| ORDER-03 | TC090 | test_order_details | Offline order details retain the matching order number, pending payment, shipping, exact product rows with quantity, unit price and subtotal, and order total | AC — project scenario acceptance criterion | Recorded UI status labels and confirmation |
| SEARCH-04 | TC091–TC092 | test_whitespace_search, test_padded_product_search | Search trims input and applies validation or matching to the trimmed term | AC — project scenario acceptance criterion | Search matching, whitespace handling and validation feedback |
| REGISTER-03 | TC093–TC094 | test_register_whitespace_first_name, test_register_case_variant_duplicate | Whitespace required names and case-variant duplicate emails are rejected | AC — project scenario acceptance criterion | Exact validation wording, confirmation and case-variant handling |
| REGISTER-04 | TC095–TC096 | test_registration_inner_password_boundaries | The adjacent inside password lengths of 7 and 63 are accepted | CFG — Password length 6–64 | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| ACCESS-01 | TC097 | test_guest_order_history_access | Guest access to order history redirects to login | AC — project scenario acceptance criterion | Redirect and billing presentation |
| ACCESS-02 | TC098 | test_new_customer_empty_order_history | A new customer does not inherit an order history | AC — project scenario acceptance criterion | Empty order history or new customer's order list |
| ACCESS-03 | TC099 | test_other_customer_order_access | A different authenticated customer is denied access to a synthetic order owner's details | AC — project scenario acceptance criterion | Redirect and billing presentation |
| PASSWORD-01 | TC100 | test_change_password_wrong_current_password | An incorrect current password is rejected and the existing credential remains usable | AC — project scenario acceptance criterion | Exact validation wording, confirmation and case-variant handling |
| CART-13 | TC101 | test_add_below_minimum_quantity | Product detail addition rejects an invalid MacBook quantity | CFG — MacBook minimum quantity 2 | Default quantity or notification behavior |
| CART-14 | TC102 | test_negative_cart_quantity | Negative quantity update preserves the existing cart line | AC — project scenario acceptance criterion | Exact negative-quantity warning; see TC102 note |
| PRICE-05 | TC103–TC104 | test_higher_speaker_price_tier | Five- and ten-unit speaker quantities apply their corresponding local price tiers | DATA — local English sample catalog and pricing | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| PASSWORD-02 | TC105 | test_change_password_state_transition | A valid password change invalidates the old credential and accepts the new one | AC — project scenario acceptance criterion | Functional outcome; exact UI wording, if asserted, follows the case baseline |
| SESSION-04 | TC106 | test_guest_cart_merges_on_login | Guest cart quantities merge with the registered account's cart at login | AC — project scenario acceptance criterion | Local merge and transfer semantics |
| ADDRESS-03 | TC107 | test_checkout_billing_error_recovery | Correcting a malformed billing email allows checkout to proceed | AC — project scenario acceptance criterion | Address validation feedback and recovery |
| ORDER-04 | TC108 | test_cancel_pending_offline_order | The owner can cancel a pending offline order while payment remains pending | AC — project scenario acceptance criterion | Recorded UI status labels and confirmation |

The 108 black-box checks cover storefront, catalog, authentication, cart, wishlist, local offline checkout/order workflows, and additional validation and state transitions. Each test's steps, expected results and execution status are recorded in [TEST_CASES.md](TEST_CASES.md).

Stage 8.1 retained the 69 requirement entries and all 108 test identifiers. All 108 cases passed the new Headless verification, and TC064 passed in Slow mode. See [PROGRESS.md](PROGRESS.md) for the new evidence and source manifest.
