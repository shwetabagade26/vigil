import requests
from vigil.http.transport import HttpTransport


class ReservationService:
    def __init__(self, transport: HttpTransport):
        self.transport = transport

    @staticmethod
    def _auth_header(token: str | None) -> dict:
        return {"Cookie": f"token={token}"} if token else {}

    def healthcheck(self) -> requests.Response:
        return self.transport.send("GET", "/ping")

    def authenticate(self, username: str, password: str) -> requests.Response:
        return self.transport.send(
            "POST",
            "/auth",
            json={"username": username, "password": password},
        )

    def list_ids(self, filters: dict | None = None) -> requests.Response:
        return self.transport.send("GET", "/booking", params=filters)

    def fetch(self, reservation_id: int) -> requests.Response:
        return self.transport.send("GET", f"/booking/{reservation_id}")

    def create(self, payload: dict) -> requests.Response:
        return self.transport.send("POST", "/booking", json=payload)

    def replace(
        self, reservation_id: int, payload: dict, token: str | None = None
    ) -> requests.Response:
        return self.transport.send(
            "PUT",
            f"/booking/{reservation_id}",
            json=payload,
            headers=self._auth_header(token),
        )

    def patch(
        self, reservation_id: int, changes: dict, token: str | None = None
    ) -> requests.Response:
        return self.transport.send(
            "PATCH",
            f"/booking/{reservation_id}",
            json=changes,
            headers=self._auth_header(token),
        )

    def remove(
        self, reservation_id: int, token: str | None = None
    ) -> requests.Response:
        return self.transport.send(
            "DELETE",
            f"/booking/{reservation_id}",
            headers=self._auth_header(token),
        )