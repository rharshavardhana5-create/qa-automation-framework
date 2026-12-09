"""Examples against real public practice sites. They need internet, so they are skipped by default.
Run them with:  pytest -m public
"""
import re

import pytest
import requests
from playwright.sync_api import expect

pytestmark = pytest.mark.public


def test_jsonplaceholder_get_post():
    r = requests.get("https://jsonplaceholder.typicode.com/posts/1", timeout=10)
    assert r.status_code == 200
    assert r.json()["id"] == 1


def test_saucedemo_login_shows_six_products(page):
    page.goto("https://www.saucedemo.com")
    page.fill("#user-name", "standard_user")
    page.fill("#password", "secret_sauce")
    page.click("#login-button")
    expect(page).to_have_url(re.compile(r"inventory\.html"))
    expect(page.locator(".inventory_item")).to_have_count(6)
