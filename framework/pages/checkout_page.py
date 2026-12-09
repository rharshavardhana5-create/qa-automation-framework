from .base_page import BasePage


class CheckoutPage(BasePage):
    path = "/checkout"

    def place_order(self, name="", postcode=""):
        self.el("name").fill(name)
        self.el("postcode").fill(postcode)
        self.el("place-order").click()

    @property
    def error(self):
        return self.el("error")

    @property
    def confirmation(self):
        return self.el("confirmation")

    @property
    def order_number(self):
        return self.el("order-number")
