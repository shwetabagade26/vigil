import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class VigilConfig:
    api_base_url: str = os.getenv(
        "VIGIL_API_BASE_URL", "https://restful-booker.herokuapp.com"
    ).rstrip("/")
    api_user: str = os.getenv("VIGIL_API_USER", "admin")
    api_pass: str = os.getenv("VIGIL_API_PASS", "password123")
    http_timeout: int = int(os.getenv("VIGIL_HTTP_TIMEOUT", "15"))

    ui_base_url: str = os.getenv(
        "VIGIL_UI_BASE_URL", "https://www.saucedemo.com"
    ).rstrip("/")
    ui_user: str = os.getenv("VIGIL_UI_USER", "standard_user")
    ui_pass: str = os.getenv("VIGIL_UI_PASS", "secret_sauce")
    headless: bool = os.getenv("VIGIL_HEADLESS", "true").lower() == "true"
    browser_channel: str = os.getenv("VIGIL_BROWSER_CHANNEL", "").strip()


settings = VigilConfig()