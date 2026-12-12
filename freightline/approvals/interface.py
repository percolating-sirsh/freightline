"""Contract for Approvals. The design stage writes this file. Agents read it and never change it.

Build signature: freightline.approvals._impl.build() -> Approvals
"""
from typing import Protocol


class Approvals(Protocol):
    """Replace this with the operations Approvals offers. Each one needs a clause in the commit that adds it."""
