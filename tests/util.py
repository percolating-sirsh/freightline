"""Load the completed real providers; missing implementations now fail acceptance."""
import importlib
from collections.abc import Callable
from typing import Any


def real(module: str) -> Callable[..., Any]:
    """Return a real build function; completed foundations never skip missing code."""
    implementation = importlib.import_module("freightline.%s._impl" % module)
    return implementation.build
