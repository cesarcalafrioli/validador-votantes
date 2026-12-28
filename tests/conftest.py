import pytest

from app import create_app
from app.config import TestConfig


@pytest.fixture
def client():
    """Fixture para criar um cliente de teste para a aplicação Flask."""
    return create_app(TestConfig).test_client()
