"""Thin wrapper around requests so tests read like the API they exercise."""
import requests


class ApiClient:
    def __init__(self, base_url):
        self.base = base_url.rstrip("/")
        self.session = requests.Session()
        self.token = None

    def _headers(self):
        return {"Authorization": f"Bearer {self.token}"} if self.token else {}

    def _req(self, method, path, **kw):
        return self.session.request(method, self.base + path, headers=self._headers(), timeout=10, **kw)

    def login(self, username, password):
        r = self._req("POST", "/api/login", json={"username": username, "password": password})
        if r.status_code == 200:
            self.token = r.json()["token"]
        return r

    def health(self):
        return self._req("GET", "/health")

    def products(self):
        return self._req("GET", "/api/products")

    def product(self, pid):
        return self._req("GET", f"/api/products/{pid}")

    def add_to_cart(self, pid, qty=1):
        return self._req("POST", "/api/cart", json={"product_id": pid, "qty": qty})

    def cart(self):
        return self._req("GET", "/api/cart")

    def remove_from_cart(self, pid):
        return self._req("DELETE", f"/api/cart/{pid}")

    def reset(self):
        return self._req("POST", "/api/_reset")
