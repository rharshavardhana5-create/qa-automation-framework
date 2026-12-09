import re

import pytest
from playwright.sync_api import expect

from framework.pages.cart_page import CartPage
from framework.pages.checkout_page import CheckoutPage
from framework.pages.products_page import ProductsPage
from tests.helpers import known_bug

pytestmark = pytest.mark.ui


@pytest.fixture
def at_checkout(logged_in_page, base_url):
    products = ProductsPage(logged_in_page, base_url)
    products.add(1)
    products.go_to_cart()
    CartPage(logged_in_page, base_url).checkout()
    return CheckoutPage(logged_in_page, base_url)


def test_happy_path_places_order_and_clears_cart(at_checkout, logged_in_page, base_url):
    at_checkout.place_order("Asha Rao", "560001")
    expect(at_checkout.confirmation).to_have_text("Thank you for your order!")
    expect(at_checkout.order_number).to_have_text(re.compile(r"Order #\d{5,}"))
    ProductsPage(logged_in_page, base_url).open()
    expect(ProductsPage(logged_in_page, base_url).badge).to_have_count(0)


def test_name_is_required(at_checkout):
    at_checkout.place_order("", "560001")
    expect(at_checkout.error).to_have_text("Name is required")
    expect(at_checkout.confirmation).to_have_count(0)


@known_bug("BUG-004")
def test_postcode_is_required(at_checkout):
    at_checkout.place_order("Asha Rao", "")
    expect(at_checkout.error).to_have_text("Postcode is required")
    expect(at_checkout.confirmation).to_have_count(0)
