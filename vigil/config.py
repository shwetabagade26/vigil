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


settings = VigilConfig()