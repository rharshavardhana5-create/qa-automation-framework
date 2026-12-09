import re

import pytest
from playwright.sync_api import expect

from framework.pages.login_page import LoginPage

pytestmark = pytest.mark.ui


def test_valid_login_lands_on_products(page, base_url):
    login = LoginPage(page, base_url).open()
    login.login("standard_user", "secret123")
    expect(page).to_have_url(re.compile(r"/products$"))
    expect(page.locator('[data-test="product-list"]')).to_be_visible()


@pytest.mark.parametrize("username,password", [
    ("standard_user", "wrong-password"),
    ("nobody", "secret123"),
    ("STANDARD_USER", "secret123"),          # usernames are case sensitive
])
def test_invalid_credentials_show_error(page, base_url, username, password):
    login = LoginPage(page, base_url).open()
    login.login(username, password)
    expect(login.error).to_have_text("Invalid username or password")
    expect(page).to_have_url(re.compile(r"/login$"))


def test_locked_user_cannot_log_in(page, base_url):
    login = LoginPage(page, base_url).open()
    login.login("locked_user", "secret123")
    expect(login.error).to_contain_text("locked")


@pytest.mark.parametrize("username,password,message", [
    ("", "secret123", "Username is required"),
    ("standard_user", "", "Password is required"),
])
def test_required_fields(page, base_url, username, password, message):
    login = LoginPage(page, base_url).open()
    login.login(username, password)
    expect(login.error).to_have_text(message)


@pytest.mark.parametrize("path", ["/products", "/cart", "/checkout"])
def test_protected_pages_redirect_to_login(page, base_url, path):
    page.goto(base_url + path)
    expect(page).to_have_url(re.compile(r"/login$"))


def test_logout_returns_to_login(logged_in_page, base_url):
    logged_in_page.locator('[data-test="logout"]').click()
    expect(logged_in_page).to_have_url(re.compile(r"/login$"))
    logged_in_page.goto(base_url + "/products")
    expect(logged_in_page).to_have_url(re.compile(r"/login$"))
