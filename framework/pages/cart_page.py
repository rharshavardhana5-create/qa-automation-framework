from .base_page import BasePage


class CartPage(BasePage):
    path = "/cart"

    @property
    def items(self):
        return self.el("cart-item")

    @property
    def total(self):
        return self.el("cart-total")

    @property
    def empty_message(self):
        return self.el("empty-cart")

    def remove(self, product_id):
        self.el(f"remove-{product_id}").click()

    def checkout(self):
        self.el("checkout").click()
