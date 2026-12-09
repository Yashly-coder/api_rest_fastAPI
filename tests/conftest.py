import os
import tempfile

# Doit être défini avant l'import de l'application (Settings est lu à l'import).
_db_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
os.environ["SECRET_KEY"] = "test-secret-key-not-for-production"
os.environ["DATABASE_URL"] = f"sqlite:///{_db_file.name}"
os.environ["ADMIN_EMAIL"] = "admin@example.com"
os.environ["ADMIN_PASSWORD"] = "AdminPass123"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:  # le with déclenche lifespan (tables + admin)
        yield c
    os.unlink(_db_file.name)


def login(client: TestClient, email: str, password: str):
    return client.post("/auth/login", data={"username": email, "password": password})


def auth_header(client: TestClient, email: str, password: str) -> dict[str, str]:
    token = login(client, email, password).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
