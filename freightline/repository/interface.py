"""Contract for Repository. The design stage writes this file. Agents read it and never change it.

Build signature: freightline.repository._impl.build() -> Repository
"""
from typing import Protocol


class Repository(Protocol):
    """Replace this with the operations Repository offers. Each one needs a clause in the commit that adds it."""
