# Requirements traceability matrix

| Requirement | Test | Function | Expected guest experience |
| --- | --- | --- | --- |
| HOME-01 | TC001 | test_homepage | Root page displays the logo and a linked category |
| LIST-01 | TC002 | test_products | Multiple featured products have visible names and prices |
| DETAIL-01 | TC003 | test_product_details | Selecting Apple MacBook Pro opens its matching heading and a price |
| AUTH-01 | TC004 | test_login_page | Login offers email, masked password and an enabled submit button |
| CART-01 | TC005 | test_cart_page | A new guest sees the empty cart message |

All five are black-box guest checks in tests/test_smoke.py. Authentication submission, order placement and payment are outside this milestone.
