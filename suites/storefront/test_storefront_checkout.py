import allure
import pytest
from vigil.config import settings
from vigil.pages.catalog_page import CatalogPage

pytestmark = pytest.mark.storefront


@allure.feature("Storefront Authentication")
@pytest.mark.smoke
def test_standard_user_signs_in_to_catalog(auth_page, page):
    auth_page.open_login()
    auth_page.sign_in(settings.ui_user, settings.ui_pass)
    CatalogPage(page, settings.ui_base_url).expect_loaded()


@allure.feature("Storefront Authentication")
@pytest.mark.security
def test_locked_out_user_is_blocked(auth_page):
    auth_page.open_login()
    auth_page.sign_in("locked_out_user", "secret_sauce")
    auth_page.expect_error_contains("Sorry, this user has been locked out.")


@allure.feature("Storefront Authentication")
@pytest.mark.security
@pytest.mark.parametrize(
    "username,password,expected_message",
    [
        ("standard_user", "wrong_pass", "Username and password do not match"),
        ("", "secret_sauce", "Username is required"),
    ],
)
def test_invalid_login_displays_validation_error(
    auth_page, username, password, expected_message
):
    auth_page.open_login()
    auth_page.sign_in(username, password)
    auth_page.expect_error_contains(expected_message)


@allure.feature("Storefront Authentication")
@pytest.mark.security
def test_unauthenticated_catalog_route_redirects_with_error(auth_page):
    auth_page.open("/inventory.html")
    auth_page.expect_error_contains(
        "You can only access '/inventory.html' when you are logged in."
    )


@allure.feature("Catalog & Cart")
def test_sort_catalog_low_to_high_orders_prices_ascending(storefront_session):
    catalog, _ = storefront_session
    catalog.sort_by("lohi")
    prices = catalog.get_displayed_prices()
    assert prices == sorted(prices), f"Prices not sorted ascending: {prices}"


@allure.feature("Catalog & Cart")
def test_add_and_remove_items_updates_cart_badge(storefront_session):
    catalog, _ = storefront_session
    catalog.add_item("sauce-labs-backpack")
    catalog.add_item("sauce-labs-bike-light")
    catalog.expect_cart_count(2)

    catalog.remove_item("sauce-labs-backpack")
    catalog.expect_cart_count(1)

    catalog.remove_item("sauce-labs-bike-light")
    catalog.expect_cart_count(0)


@allure.feature("Checkout Flow")
@pytest.mark.smoke
def test_e2e_checkout_verifies_totals_and_confirms_order(storefront_session):
    catalog, checkout = storefront_session
    catalog.add_item("sauce-labs-backpack")
    catalog.add_item("sauce-labs-bike-light")
    catalog.expect_cart_count(2)

    catalog.open_cart()
    checkout.start_checkout()
    checkout.fill_customer_info("Shweta", "Bagade", "411058")

    subtotal, tax, total = checkout.get_totals()
    assert subtotal > 0
    assert tax > 0
    assert round(subtotal + tax, 2) == total

    checkout.finish_order()
    checkout.expect_order_confirmed()


@allure.feature("Checkout Flow")
def test_checkout_blocks_missing_postal_code(storefront_session):
    catalog, checkout = storefront_session
    catalog.add_item("sauce-labs-backpack")
    catalog.open_cart()
    checkout.start_checkout()
    checkout.fill_customer_info("Shweta", "Bagade", "")
    checkout.expect_error_contains("Postal Code is required")