import importlib
import os

import pytest

# Gating runs test the real parts only. Set P8_FAKES=1 to check the fakes against the contracts as well.
KINDS = ["fake", "real"] if os.environ.get("P8_FAKES") else ["real"]


def real(module: str):
    """The real build function of a module, or skip the test if that module is not built yet."""
    try:
        impl = importlib.import_module("freightline.%s._impl" % module)
    except ModuleNotFoundError as e:
        if e.name and e.name.startswith("freightline.%s" % module):
            pytest.skip("%s is not built yet" % module)
        raise
    if not hasattr(impl, "build"):
        pytest.skip("%s has no build() yet" % module)
    return impl.build
