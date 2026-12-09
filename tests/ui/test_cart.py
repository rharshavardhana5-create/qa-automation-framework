import pytest
from playwright.sync_api import expect

from framework.pages.cart_page import CartPage
from framework.pages.products_page import ProductsPage

pytestmark = pytest.mark.ui
PRICES = {1: "29.99", 2: "9.99", 3: "15.99", 4: "49.99"}


def test_catalogue_shows_four_products(logged_in_page, base_url):
    products = ProductsPage(logged_in_page, base_url)
    expect(products.product_list.locator("> div")).to_have_count(4)


def test_cart_badge_counts_items(logged_in_page, base_url):
    products = ProductsPage(logged_in_page, base_url)
    expect(products.badge).to_have_count(0)
    products.add(1)
    expect(products.badge).to_have_text("1")
    products.add(2)
    expect(products.badge).to_have_text("2")


def test_adding_same_product_twice_increases_quantity(logged_in_page, base_url):
    products = ProductsPage(logged_in_page, base_url)
    products.add(3)
    products.add(3)
    products.go_to_cart()
    cart = CartPage(logged_in_page, base_url)
    expect(cart.items).to_have_count(1)
    expect(cart.items.locator('[data-test="cart-qty"]')).to_have_text("2")


@pytest.mark.parametrize("product_id", [1, 2, 3, 4])
def test_cart_total_matches_product_price(logged_in_page, base_url, product_id):
    products = ProductsPage(logged_in_page, base_url)
    products.add(product_id)
    products.go_to_cart()
    expect(CartPage(logged_in_page, base_url).total).to_have_text(f"${PRICES[product_id]}")


def test_cart_total_with_several_products(logged_in_page, base_url):
    products = ProductsPage(logged_in_page, base_url)
    products.add(1)
    products.add(2)
    products.add(2)
    products.go_to_cart()
    expect(CartPage(logged_in_page, base_url).total).to_have_text("$49.97")     # 29.99 + 2 x 9.99


def test_remove_item_empties_cart(logged_in_page, base_url):
    products = ProductsPage(logged_in_page, base_url)
    products.add(4)
    products.go_to_cart()
    cart = CartPage(logged_in_page, base_url)
    cart.remove(4)
    expect(cart.empty_message).to_be_visible()
    expect(cart.items).to_have_count(0)
