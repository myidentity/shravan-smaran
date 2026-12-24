import pytest

from tests.made_night import night_in


@pytest.fixture(scope="session")
def made_night(tmp_path_factory):
    return night_in(tmp_path_factory.mktemp("night"))
