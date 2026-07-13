import re
from decimal import Decimal


def amount_from_text(text: str) -> Decimal:
    match = re.search(r"-?\d[\d,]*\.\d{2}", text)
    if not match:
        raise ValueError(f"Cannot extract monetary amount from: {text!r}")
    return Decimal(match.group().replace(",", ""))


def odds_from_text(text: str) -> Decimal:
    values = re.findall(r"\d+(?:\.\d+)?", text)
    if not values:
        raise ValueError(f"Cannot extract odds from: {text!r}")
    return Decimal(values[-1])
