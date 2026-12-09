import pytest

from tests.helpers import known_bug

pytestmark = pytest.mark.api


def test_product_list_schema(auth_api):
    r = auth_api.products()
    assert r.status_code == 200
    items = r.json()
    assert len(items) == 4
    for p in items:
        assert set(p) == {"id", "name", "price"}
        assert isinstance(p["id"], int) and isinstance(p["name"], str) and isinstance(p["price"], float)


@pytest.mark.parametrize("pid", [1, 2, 3, 4])
def test_get_single_product(auth_api, pid):
    r = auth_api.product(pid)
    assert r.status_code == 200
    body = r.json()
    assert body["id"] == pid and body["price"] > 0


@known_bug("BUG-005")
def test_unknown_product_returns_404(auth_api):
    assert auth_api.product(999).status_code == 404


def test_product_endpoint_is_fast(auth_api):
    assert auth_api.products().elapsed.total_seconds() < 1.0
