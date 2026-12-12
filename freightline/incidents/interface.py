"""Contract for Incidents. The design stage writes this file. Agents read it and never change it.

Build signature: freightline.incidents._impl.build() -> Incidents
"""
from typing import Protocol


class Incidents(Protocol):
    """Replace this with the operations Incidents offers. Each one needs a clause in the commit that adds it."""
