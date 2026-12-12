"""Contract for Shipments. The design stage writes this file. Agents read it and never change it.

Build signature: freightline.shipments._impl.build() -> Shipments
"""
from typing import Protocol


class Shipments(Protocol):
    """Replace this with the operations Shipments offers. Each one needs a clause in the commit that adds it."""
