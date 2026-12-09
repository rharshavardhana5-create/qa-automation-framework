import pytest

from tests.helpers import known_bug

pytestmark = pytest.mark.api


def test_health(api):
    r = api.health()
    assert r.status_code == 200 and r.json() == {"status": "ok"}


def test_login_returns_token(api):
    r = api.login("standard_user", "secret123")
    assert r.status_code == 200
    assert len(r.json()["token"]) >= 16


@pytest.mark.parametrize("username,password,status", [
    ("standard_user", "wrong", 401),
    ("nobody", "secret123", 401),
    ("locked_user", "secret123", 423),
    ("", "secret123", 400),
    ("standard_user", "", 400),
])
def test_login_status_codes(api, username, password, status):
    assert api.login(username, password).status_code == status


@known_bug("BUG-002")
def test_login_error_does_not_reveal_which_field_was_wrong(api):
    wrong_user = api.login("nobody", "secret123").json()["error"]
    wrong_password = api.login("standard_user", "wrong").json()["error"]
    assert wrong_user == wrong_password


@pytest.mark.parametrize("token", [None, "not-a-real-token"])
def test_protected_endpoint_requires_valid_token(api, token):
    api.token = token
    assert api.products().status_code == 401
