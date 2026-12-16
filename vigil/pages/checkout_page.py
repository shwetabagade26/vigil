from playwright.sync_api import expect
from vigil.pages.base_page import BasePage


class CheckoutPage(BasePage):
    def start_checkout(self) -> None:
        self.expect_url_contains("/cart.html")
        self.page.get_by_test_id("checkout").click()

    def fill_customer_info(self, first_name: str, last_name: str, postal_code: str) -> None:
        self.page.get_by_test_id("firstName").fill(first_name)
        self.page.get_by_test_id("lastName").fill(last_name)
        self.page.get_by_test_id("postalCode").fill(postal_code)
        self.page.get_by_test_id("continue").click()

    def _parse_amount(self, test_id: str) -> float:
        raw = self.page.get_by_test_id(test_id).inner_text()
        return float(raw.split("$")[-1].strip())

    def get_totals(self) -> tuple[float, float, float]:
        self.expect_url_contains("/checkout-step-two.html")
        subtotal = self._parse_amount("subtotal-label")
        tax = self._parse_amount("tax-label")
        total = self._parse_amount("total-label")
        return subtotal, tax, total

    def finish_order(self) -> None:
        self.page.get_by_test_id("finish").click()

    def expect_order_confirmed(self) -> None:
        self.expect_url_contains("/checkout-complete.html")
        expect(self.page.get_by_test_id("complete-header")).to_have_text(
            "Thank you for your order!"
        )

    def expect_error_contains(self, expected_text: str) -> None:
        error_banner = self.page.get_by_test_id("error")
        expect(error_banner).to_be_visible()
        expect(error_banner).to_contain_text(expected_text)