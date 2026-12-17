import allure
import pytest
from playwright.sync_api import Browser, Page, sync_playwright
from vigil.config import settings
from vigil.data.builders import build_reservation
from vigil.http.transport import HttpTransport
from vigil.pages.auth_page import AuthPage
from vigil.pages.catalog_page import CatalogPage
from vigil.pages.checkout_page import CheckoutPage
from vigil.services.reservation_service import ReservationService


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


# ---------------- API Fixtures ---------------- #


@pytest.fixture(scope="session")
def reservation_service() -> ReservationService:
    transport = HttpTransport(
        base_url=settings.api_base_url,
        timeout=settings.http_timeout,
    )
    return ReservationService(transport=transport)


@pytest.fixture(scope="session")
def session_token(reservation_service: ReservationService) -> str:
    resp = reservation_service.authenticate(settings.api_user, settings.api_pass)
    assert resp.status_code == 200, f"Authentication failed: {resp.text}"
    token = resp.json().get("token")
    assert token, f"Auth response missing token: {resp.text}"
    return token


@pytest.fixture
def active_reservation(
    reservation_service: ReservationService,
    session_token: str,
):
    payload = build_reservation()
    resp = reservation_service.create(payload)
    assert resp.status_code == 200, f"Fixture setup failed: {resp.text}"
    reservation_id = resp.json()["bookingid"]

    yield reservation_id, payload

    reservation_service.remove(reservation_id, token=session_token)


# ---------------- UI Fixtures ---------------- #


@pytest.fixture(scope="session")
def browser() -> Browser:
    with sync_playwright() as p:
        p.selectors.set_test_id_attribute("data-test")
        launch_options = {
            "headless": settings.headless
        }
        if settings.browser_channel:
            launch_options["channel"] = settings.browser_channel

        launched = p.chromium.launch(**launch_options)
        yield launched
        launched.close()


@pytest.fixture
def page(browser: Browser, request: pytest.FixtureRequest) -> Page:
    context = browser.new_context(viewport={"width": 1280, "height": 800})
    new_page = context.new_page()

    yield new_page

    rep_call = getattr(request.node, "rep_call", None)
    if rep_call and rep_call.failed:
        allure.attach(
            new_page.screenshot(full_page=True),
            name=f"failure-{request.node.name}",
            attachment_type=allure.attachment_type.PNG,
        )

    context.close()


@pytest.fixture
def auth_page(page: Page) -> AuthPage:
    return AuthPage(page, settings.ui_base_url)


@pytest.fixture
def storefront_session(page: Page) -> tuple[CatalogPage, CheckoutPage]:
    auth = AuthPage(page, settings.ui_base_url)
    auth.open_login()
    auth.sign_in(settings.ui_user, settings.ui_pass)

    catalog = CatalogPage(page, settings.ui_base_url)
    catalog.expect_loaded()
    return catalog, CheckoutPage(page, settings.ui_base_url)