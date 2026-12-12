"""Contract for Identity. The design stage writes this file. Agents read it and never change it.

Build signature: freightline.identity._impl.build() -> Identity
"""
from typing import Protocol


class Identity(Protocol):
    """Replace this with the operations Identity offers. Each one needs a clause in the commit that adds it."""
