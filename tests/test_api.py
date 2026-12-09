from datetime import timedelta

from sqlalchemy import select

from app.database import SessionLocal
from app.models import User
from app.security import create_access_token
from tests.conftest import auth_header, login

USER = {"email": "alice@example.com", "full_name": "Alice Test", "password": "Password123"}


def test_root(client):
    assert client.get("/").json()["status"] == "ok"


def test_register_success(client):
    r = client.post("/auth/register", json=USER)
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == USER["email"]
    assert body["role"] == "user"
    assert "password" not in body and "hashed_password" not in body


def test_register_duplicate_email(client):
    r = client.post("/auth/register", json={**USER, "email": "ALICE@example.com"})
    assert r.status_code == 409


def test_register_validation(client):
    assert client.post("/auth/register", json={**USER, "email": "pas-un-mail"}).status_code == 422
    assert client.post("/auth/register", json={**USER, "email": "b@example.com", "password": "court"}).status_code == 422


def test_password_is_hashed_in_db(client):
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == USER["email"]))
    assert user.hashed_password != USER["password"]
    assert user.hashed_password.startswith("$2")  # préfixe bcrypt


def test_login_success_returns_jwt(client):
    r = login(client, USER["email"], USER["password"])
    assert r.status_code == 200
    body = r.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"].count(".") == 2  # header.payload.signature


def test_login_wrong_password(client):
    assert login(client, USER["email"], "MauvaisMotDePasse").status_code == 401


def test_login_unknown_user(client):
    assert login(client, "inconnu@example.com", "Password123").status_code == 401


def test_me_with_valid_token(client):
    r = client.get("/users/me", headers=auth_header(client, USER["email"], USER["password"]))
    assert r.status_code == 200
    assert r.json()["email"] == USER["email"]


def test_me_without_token(client):
    assert client.get("/users/me").status_code == 401


def test_me_with_invalid_token(client):
    r = client.get("/users/me", headers={"Authorization": "Bearer abc.def.ghi"})
    assert r.status_code == 401


def test_me_with_expired_token(client):
    token = create_access_token(USER["email"], expires_minutes=-1)
    r = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401


def test_me_with_tampered_token(client):
    token = create_access_token(USER["email"])
    r = client.get("/users/me", headers={"Authorization": f"Bearer {token[:-2]}xx"})
    assert r.status_code == 401


def test_list_users_forbidden_for_regular_user(client):
    r = client.get("/users", headers=auth_header(client, USER["email"], USER["password"]))
    assert r.status_code == 403


def test_list_users_requires_token(client):
    assert client.get("/users").status_code == 401


def test_admin_can_list_and_manage_users(client):
    admin = auth_header(client, "admin@example.com", "AdminPass123")
    users = client.get("/users", headers=admin)
    assert users.status_code == 200
    emails = {u["email"] for u in users.json()}
    assert {"admin@example.com", USER["email"]} <= emails

    victim = client.post(
        "/auth/register", json={"email": "bob@example.com", "full_name": "Bob Test", "password": "Password123"}
    ).json()
    r = client.patch(f"/users/{victim['id']}/deactivate", headers=admin)
    assert r.status_code == 200 and r.json()["is_active"] is False
    assert login(client, "bob@example.com", "Password123").status_code == 401

    assert client.delete(f"/users/{victim['id']}", headers=admin).status_code == 204
    assert client.delete(f"/users/{victim['id']}", headers=admin).status_code == 404


def test_admin_cannot_delete_self(client):
    admin = auth_header(client, "admin@example.com", "AdminPass123")
    me = client.get("/users/me", headers=admin).json()
    assert client.delete(f"/users/{me['id']}", headers=admin).status_code == 400


def test_swagger_docs_available(client):
    assert client.get("/docs").status_code == 200
    paths = client.get("/openapi.json").json()["paths"]
    assert {"/", "/auth/register", "/auth/login", "/users/me", "/users"} <= set(paths)
