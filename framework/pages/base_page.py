class BasePage:
    """Page Object base: all locators use stable data-test attributes, never brittle CSS paths."""
    path = "/"

    def __init__(self, page, base_url):
        self.page, self.base_url = page, base_url

    def open(self):
        self.page.goto(self.base_url + self.path)
        return self

    def el(self, name):
        return self.page.locator(f'[data-test="{name}"]')
