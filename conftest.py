import pytest
from vigil.config import settings
from vigil.data.builders import build_reservation
from vigil.http.transport import HttpTransport
from vigil.services.reservation_service import ReservationService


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

    # Teardown: remove record if the test did not already delete it
    reservation_service.remove(reservation_id, token=session_token)