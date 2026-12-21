import os
import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("APP_ENV", "test")

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c
