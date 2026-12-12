"""Contract for Telemetry. The design stage writes this file. Agents read it and never change it.

Build signature: freightline.telemetry._impl.build() -> Telemetry
"""
from typing import Protocol


class Telemetry(Protocol):
    """Replace this with the operations Telemetry offers. Each one needs a clause in the commit that adds it."""
