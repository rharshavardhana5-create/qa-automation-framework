# Bug reports

Each bug is covered by an automated test marked `@known_bug("BUG-00X")`.

## BUG-001: API cart total ignores quantity
| | |
|---|---|
| Severity / Priority | High / High (customers are shown the wrong amount) |
| Component | `GET /api/cart` |
| Test | `tests/api/test_cart_api.py::test_total_respects_quantity` |

**Steps:** log in via `/api/login`, `POST /api/cart` with `{"product_id": 2, "qty": 3}`, then `GET /api/cart`.
**Expected:** `total` = 29.97 (3 x 9.99).
**Actual:** `total` = 9.99, the quantity is ignored.
**Note:** the UI cart page shows the correct total, so the UI and API disagree.

## BUG-002: Login error reveals whether a username exists
| | |
|---|---|
| Severity / Priority | Medium / Medium (security: username enumeration, OWASP A07) |
| Component | `POST /api/login` |
| Test | `tests/api/test_auth_api.py::test_login_error_does_not_reveal_which_field_was_wrong` |

**Steps:** `POST /api/login` with an unknown username, then again with a valid username and a wrong password.
**Expected:** the same generic message for both, for example "Invalid credentials".
**Actual:** "User not found" for the first and "Wrong password" for the second, so an attacker can list valid usernames.

## BUG-003: Zero and negative quantities accepted
| | |
|---|---|
| Severity / Priority | High / High (can produce negative totals and invalid orders) |
| Component | `POST /api/cart` |
| Test | `tests/api/test_cart_api.py::test_non_positive_quantity_is_rejected[0 and -1]` |

**Steps:** `POST /api/cart` with `{"product_id": 1, "qty": -1}`.
**Expected:** `400 Bad Request` with a validation message.
**Actual:** `201 Created`, the item is stored with an invalid quantity.

## BUG-004: Checkout accepts an empty postcode
| | |
|---|---|
| Severity / Priority | Medium / Medium (orders cannot be delivered) |
| Component | Checkout page |
| Test | `tests/ui/test_checkout.py::test_postcode_is_required` |

**Steps:** add any product, open Checkout, enter a name, leave Postcode empty, click "Place order".
**Expected:** error "Postcode is required" and the order is not placed.
**Actual:** the order is confirmed.

## BUG-005: Unknown product id returns 200 with an empty body
| | |
|---|---|
| Severity / Priority | Low / Medium (wrong status code, breaks client error handling) |
| Component | `GET /api/products/{id}` |
| Test | `tests/api/test_products_api.py::test_unknown_product_returns_404` |

**Steps:** `GET /api/products/999` with a valid token.
**Expected:** `404 Not Found`.
**Actual:** `200 OK` with `{}`.
