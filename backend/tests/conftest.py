"""Pytest fixtures providing an isolated test SQLite database and FastAPI TestClient."""

from __future__ import annotations

import os
from pathlib import Path
import sys
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / "ml_engine" / "reports" / ".mpl_cache"))

from backend.app.core.security import get_password_hash
from backend.app.database.connection import Base
from backend.app.database.models import User
from backend.app.database.session import get_db
from backend.app.main import app


@pytest.fixture(scope="module")
def test_db_session_factory():
    tmp_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    tmp_file.close()
    engine = create_engine(f"sqlite:///{tmp_file.name}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    # Seed one test admin user
    db = TestingSessionLocal()
    db.add(
        User(
            full_name="Test Admin",
            email="testadmin@smartlead.demo",
            hashed_password=get_password_hash("TestPass#2026"),
            role="admin",
            is_active=True,
        )
    )
    db.commit()
    db.close()

    yield TestingSessionLocal

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    Path(tmp_file.name).unlink(missing_ok=True)


@pytest.fixture(scope="module")
def client(test_db_session_factory):
    def override_get_db():
        db = test_db_session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture(scope="module")
def auth_headers(client):
    res = client.post(
        "/api/v1/auth/login",
        json={"email": "testadmin@smartlead.demo", "password": "TestPass#2026"},
    )
    assert res.status_code == 200
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
