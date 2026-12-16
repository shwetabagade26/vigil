from playwright.sync_api import expect
from vigil.pages.base_page import BasePage


class CatalogPage(BasePage):
    def expect_loaded(self) -> None:
        self.expect_url_contains("/inventory.html")
        expect(self.page.get_by_test_id("title")).to_have_text("Products")

    def add_item(self, item_slug: str) -> None:
        self.page.get_by_test_id(f"add-to-cart-{item_slug}").click()

    def remove_item(self, item_slug: str) -> None:
        self.page.get_by_test_id(f"remove-{item_slug}").click()

    def sort_by(self, sort_value: str) -> None:
        self.page.get_by_test_id("product-sort-container").select_option(sort_value)

    def get_displayed_prices(self) -> list[float]:
        price_texts = self.page.get_by_test_id("inventory-item-price").all_inner_texts()
        return [float(text.replace("$", "").strip()) for text in price_texts]

    def expect_cart_count(self, expected_count: int) -> None:
        badge = self.page.get_by_test_id("shopping-cart-badge")
        if expected_count == 0:
            expect(badge).to_have_count(0)
        else:
            expect(badge).to_have_text(str(expected_count))

    def open_cart(self) -> None:
        self.page.get_by_test_id("shopping-cart-link").click()