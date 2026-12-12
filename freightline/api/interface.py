"""Contract for Api. The design stage writes this file. Agents read it and never change it.

Build signature: freightline.api._impl.build() -> Api
"""
from typing import Protocol


class Api(Protocol):
    """Replace this with the operations Api offers. Each one needs a clause in the commit that adds it."""
