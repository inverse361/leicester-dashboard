import pytest

from src.database import connect


@pytest.fixture(scope="session")
def connection():
    return connect()
