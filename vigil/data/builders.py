import random
import string
from datetime import date, timedelta

GUEST_PROFILES = [
    ("Ananya", "Kulkarni", "Early Check-in"),
    ("Rohan", "Deshmukh", "Airport Pickup"),
    ("Meera", "Joshi", "Breakfast Included"),
    ("Siddharth", "Patil", "High Floor Quiet Room"),
]


def _unique_tag(length: int = 4) -> str:
    return "".join(random.choices(string.ascii_lowercase, k=length))


def build_reservation(
    firstname: str | None = None,
    lastname: str | None = None,
    totalprice: int | None = None,
    depositpaid: bool = True,
    nights: int = 4,
    additionalneeds: str | None = None,
) -> dict:
    base_first, base_last, base_need = random.choice(GUEST_PROFILES)
    checkin = date.today() + timedelta(days=random.randint(5, 30))
    checkout = checkin + timedelta(days=nights)

    return {
        "firstname": firstname or f"{base_first}{_unique_tag()}",
        "lastname": lastname or base_last,
        "totalprice": totalprice if totalprice is not None else random.randint(3200, 9500),
        "depositpaid": depositpaid,
        "bookingdates": {
            "checkin": checkin.isoformat(),
            "checkout": checkout.isoformat(),
        },
        "additionalneeds": additionalneeds or base_need,
    }