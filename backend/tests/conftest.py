import pytest
from fastapi.testclient import TestClient

from codesentinel_api.config import Settings
from codesentinel_api.main import create_app


@pytest.fixture
def demo_client():
    config = Settings(_env_file=None, environment="test", demo_enabled=True)
    with TestClient(create_app(config)) as client:
        yield client
