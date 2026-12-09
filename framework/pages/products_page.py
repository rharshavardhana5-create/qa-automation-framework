from .base_page import BasePage


class ProductsPage(BasePage):
    path = "/products"

    def add(self, product_id):
        self.el(f"add-{product_id}").click()

    @property
    def badge(self):
        return self.el("cart-badge")

    @property
    def product_list(self):
        return self.el("product-list")

    def go_to_cart(self):
        self.el("cart-link").click()
