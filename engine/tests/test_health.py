"""Check the health response in both engine modes."""

import pytest
from fastapi.testclient import TestClient

from bookreader_engine.config import Settings
from bookreader_engine.main import create_app


@pytest.mark.parametrize("mode", ["local", "cloud"])
def test_health(mode):
    """Return HTTP 200 and the configured mode."""
    with TestClient(create_app(Settings(mode=mode))) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "mode": mode}
