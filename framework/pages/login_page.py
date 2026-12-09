from .base_page import BasePage


class LoginPage(BasePage):
    path = "/login"

    def login(self, username, password):
        self.el("username").fill(username)
        self.el("password").fill(password)
        self.el("login-button").click()

    @property
    def error(self):
        return self.el("error")
