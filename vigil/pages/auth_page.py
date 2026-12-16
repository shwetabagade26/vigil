from playwright.sync_api import expect
from vigil.pages.base_page import BasePage


class AuthPage(BasePage):
    def open_login(self) -> None:
        self.open("/")

    def sign_in(self, username: str, password: str) -> None:
        self.page.get_by_test_id("username").fill(username)
        self.page.get_by_test_id("password").fill(password)
        self.page.get_by_test_id("login-button").click()

    def expect_error_contains(self, expected_text: str) -> None:
        error_banner = self.page.get_by_test_id("error")
        expect(error_banner).to_be_visible()
        expect(error_banner).to_contain_text(expected_text)