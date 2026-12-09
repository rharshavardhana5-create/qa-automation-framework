import pytest

from tests.helpers import known_bug

pytestmark = pytest.mark.api


def test_add_item_returns_201(auth_api):
    r = auth_api.add_to_cart(1, 2)
    assert r.status_code == 201
    assert r.json() == {"product_id": 1, "qty": 2}


def test_cart_lists_added_items(auth_api):
    auth_api.add_to_cart(2)
    auth_api.add_to_cart(3)
    items = auth_api.cart().json()["items"]
    assert sorted(i["product_id"] for i in items) == [2, 3]


def test_total_for_single_quantity(auth_api):
    auth_api.add_to_cart(1)
    auth_api.add_to_cart(2)
    assert auth_api.cart().json()["total"] == pytest.approx(39.98)


@known_bug("BUG-001")
def test_total_respects_quantity(auth_api):
    auth_api.add_to_cart(2, 3)
    assert auth_api.cart().json()["total"] == pytest.approx(29.97)      # 3 x 9.99


@known_bug("BUG-003")
@pytest.mark.parametrize("qty", [0, -1])
def test_non_positive_quantity_is_rejected(auth_api, qty):
    assert auth_api.add_to_cart(1, qty).status_code == 400


def test_unknown_product_cannot_be_added(auth_api):
    assert auth_api.add_to_cart(999).status_code == 404


def test_remove_item(auth_api):
    auth_api.add_to_cart(4)
    assert auth_api.remove_from_cart(4).status_code == 204
    assert auth_api.cart().json()["items"] == []


def test_remove_missing_item_returns_404(auth_api):
    assert auth_api.remove_from_cart(4).status_code == 404
