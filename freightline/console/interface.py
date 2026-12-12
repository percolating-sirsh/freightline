"""Contract for Console. The design stage writes this file. Agents read it and never change it.

Build signature: freightline.console._impl.build() -> Console
"""
from typing import Protocol


class Console(Protocol):
    """Replace this with the operations Console offers. Each one needs a clause in the commit that adds it."""
