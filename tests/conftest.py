import logging
import os
import threading

import pytest
import requests
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from demo_app.app import create_app
from framework.api_client import ApiClient

logging.getLogger("werkzeug").setLevel(logging.ERROR)      # keep test output readable
HEADED = os.environ.get("HEADED") == "1"
SHOTS = os.path.join("reports", "screenshots")


@pytest.fixture(scope="session")
def base_url():
    """Start the demo shop on a free port for the whole run (or use BASE_URL to test another deployment)."""
    if os.environ.get("BASE_URL"):
        yield os.environ["BASE_URL"].rstrip("/")
        return
    server = make_server("127.0.0.1", 0, create_app(), threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture(autouse=True)
def clean_state(base_url):
    requests.post(base_url + "/api/_reset", timeout=10)


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(headless=not HEADED)
        yield b
        b.close()


@pytest.fixture
def page(browser, request):
    context = browser.new_context(viewport={"width": 1100, "height": 800})
    pg = context.new_page()
    pg.set_default_timeout(5000)
    yield pg
    rep = getattr(request.node, "rep_call", None)
    if rep is not None and rep.failed:
        os.makedirs(SHOTS, exist_ok=True)
        pg.screenshot(path=os.path.join(SHOTS, request.node.name.replace("/", "_")[:80] + ".png"))
    context.close()


@pytest.fixture
def logged_in_page(page, base_url):
    from framework.pages.login_page import LoginPage
    LoginPage(page, base_url).open().login("standard_user", "secret123")
    return page


@pytest.fixture
def api(base_url):
    return ApiClient(base_url)


@pytest.fixture
def auth_api(api):
    assert api.login("standard_user", "secret123").status_code == 200
    return api


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Remember each phase's result so the page fixture can take a screenshot when a test fails."""
    outcome = yield
    setattr(item, "rep_" + call.when, outcome.get_result())
