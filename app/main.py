from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import select

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.models import User
from app.routers import auth, users
from app.security import hash_password


def seed_admin() -> None:
    """Crée le compte administrateur initial depuis ADMIN_EMAIL / ADMIN_PASSWORD."""
    if not (settings.admin_email and settings.admin_password):
        return
    email = settings.admin_email.lower()
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.email == email)) is None:
            db.add(
                User(
                    email=email,
                    full_name="Administrateur",
                    hashed_password=hash_password(settings.admin_password),
                    role="admin",
                )
            )
            db.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_admin()
    yield


app = FastAPI(
    title="API REST sécurisée",
    description="Authentification JWT, gestion des utilisateurs (FastAPI + SQLAlchemy + SQLite).",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(users.router)


@app.get("/", tags=["Santé"])
def root() -> dict[str, str]:
    return {"status": "ok", "message": "API opérationnelle"}
