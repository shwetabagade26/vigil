import json
import allure
import requests


class HttpTransport:
    def __init__(self, base_url: str, timeout: int = 15):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
        )

    def send(self, method: str, path: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{path}"
        response = self.session.request(
            method=method,
            url=url,
            timeout=self.timeout,
            **kwargs,
        )

        trace = {
            "method": method,
            "url": url,
            "status_code": response.status_code,
            "elapsed_ms": round(response.elapsed.total_seconds() * 1000, 2),
            "body_preview": response.text[:1000],
        }
        allure.attach(
            json.dumps(trace, indent=2),
            name=f"{method} {path} [{response.status_code}]",
            attachment_type=allure.attachment_type.JSON,
        )
        return response