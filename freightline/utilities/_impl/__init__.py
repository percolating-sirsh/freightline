"""Exact formatting and timezone-aware timestamps shared across tiers."""
from datetime import datetime, timezone
from freightline.utilities.interface import Utilities


class Values:
    def utc_now(self) -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def money(self, amount_minor: int) -> str:
        sign = "-" if amount_minor < 0 else ""
        whole, cents = divmod(abs(amount_minor), 100)
        return f"{sign}£{whole:,}.{cents:02d}"


def build() -> Utilities:
    return Values()
