import pytest

from tests.made_night import night_in


@pytest.fixture(scope="session")
def made_night(tmp_path_factory):
    return night_in(tmp_path_factory.mktemp("night"))


@pytest.fixture(scope="session")
def one_night(tmp_path_factory):
    """The same book where Night Two is not here: then everything is as if nobody had heard of it."""
    return night_in(tmp_path_factory.mktemp("one-night"), nights=1)
