"""Contract tests for Repository. Each docstring starts with the clause it tests."""
from tests.util import real


def test_repository_is_built() -> None:
    """REP-1: repository exposes build()."""
    assert callable(real("repository"))
