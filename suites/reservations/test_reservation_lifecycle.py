import allure
import pytest
from jsonschema import validate
from vigil.contracts.reservation_contracts import (
    RESERVATION_CREATED_CONTRACT,
    RESERVATION_INDEX_CONTRACT,
    RESERVATION_RECORD_CONTRACT,
)
from vigil.data.builders import build_reservation

pytestmark = pytest.mark.reservations


@allure.feature("Service Health & Auth")
@pytest.mark.smoke
def test_service_responds_to_healthcheck(reservation_service):
    resp = reservation_service.healthcheck()
    assert resp.status_code == 201


@allure.feature("Service Health & Auth")
@pytest.mark.smoke
def test_valid_credentials_issue_session_token(session_token):
    assert isinstance(session_token, str) and len(session_token) > 5


@allure.feature("Service Health & Auth")
@pytest.mark.security
@pytest.mark.parametrize(
    "username,password",
    [
        ("admin", "invalid-pass"),
        ("unknown-operator", "password123"),
    ],
)
def test_invalid_credentials_do_not_issue_token(reservation_service, username, password):
    resp = reservation_service.authenticate(username, password)
    body = resp.json()
    assert resp.status_code == 200
    assert "token" not in body
    assert body.get("reason") == "Bad credentials"


@allure.feature("Reservation Lifecycle")
@pytest.mark.smoke
def test_index_returns_valid_reservation_ids(reservation_service):
    resp = reservation_service.list_ids()
    assert resp.status_code == 200
    body = resp.json()
    validate(instance=body, schema=RESERVATION_INDEX_CONTRACT)
    assert len(body) > 0


@allure.feature("Reservation Lifecycle")
@pytest.mark.smoke
def test_create_reservation_satisfies_contract(reservation_service, session_token):
    payload = build_reservation(additionalneeds="Late Night Check-in")
    resp = reservation_service.create(payload)

    assert resp.status_code == 200
    body = resp.json()
    validate(instance=body, schema=RESERVATION_CREATED_CONTRACT)
    assert body["booking"] == payload

    reservation_service.remove(body["bookingid"], token=session_token)


@allure.feature("Reservation Lifecycle")
def test_fetch_reservation_returns_exact_persisted_state(
    reservation_service, active_reservation
):
    reservation_id, expected = active_reservation
    resp = reservation_service.fetch(reservation_id)

    assert resp.status_code == 200
    body = resp.json()
    validate(instance=body, schema=RESERVATION_RECORD_CONTRACT)
    assert body == expected


@allure.feature("Reservation Lifecycle")
def test_filter_reservations_by_guest_name(reservation_service, active_reservation):
    reservation_id, payload = active_reservation
    resp = reservation_service.list_ids(
        filters={
            "firstname": payload["firstname"],
            "lastname": payload["lastname"],
        }
    )

    assert resp.status_code == 200
    returned_ids = [row["bookingid"] for row in resp.json()]
    assert reservation_id in returned_ids


@allure.feature("Reservation Lifecycle")
def test_put_replaces_entire_reservation_record(
    reservation_service, session_token, active_reservation
):
    reservation_id, original = active_reservation
    replacement = {
        **original,
        "totalprice": 7800,
        "additionalneeds": "Cab to Pune Station",
    }

    resp = reservation_service.replace(reservation_id, replacement, token=session_token)
    assert resp.status_code == 200
    body = resp.json()
    validate(instance=body, schema=RESERVATION_RECORD_CONTRACT)
    assert body["totalprice"] == 7800
    assert body["additionalneeds"] == "Cab to Pune Station"


@allure.feature("Reservation Lifecycle")
def test_patch_updates_subset_of_fields(
    reservation_service, session_token, active_reservation
):
    reservation_id, original = active_reservation
    resp = reservation_service.patch(
        reservation_id,
        {"additionalneeds": "Vegetarian Breakfast"},
        token=session_token,
    )

    assert resp.status_code == 200
    body = resp.json()
    validate(instance=body, schema=RESERVATION_RECORD_CONTRACT)
    assert body["additionalneeds"] == "Vegetarian Breakfast"
    assert body["firstname"] == original["firstname"]


@allure.feature("Access Control")
@pytest.mark.security
def test_unauthenticated_mutation_is_rejected(reservation_service, active_reservation):
    reservation_id, payload = active_reservation
    resp = reservation_service.replace(reservation_id, payload, token=None)
    assert resp.status_code == 403


@allure.feature("Reservation Lifecycle")
def test_deleted_reservation_returns_404_on_refetch(
    reservation_service, session_token, active_reservation
):
    reservation_id, _ = active_reservation

    delete_resp = reservation_service.remove(reservation_id, token=session_token)
    assert delete_resp.status_code == 201

    fetch_resp = reservation_service.fetch(reservation_id)
    assert fetch_resp.status_code == 404