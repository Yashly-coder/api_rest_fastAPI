# Architecture

## Vue d'ensemble

```
Client ──HTTP──▶ FastAPI (routers) ──▶ dépendances (JWT, rôles) ──▶ SQLAlchemy ──▶ SQLite
                      │
                      └── schémas Pydantic (validation entrée / sortie)
```

## Modules (`app/`)

| Fichier | Responsabilité |
|---|---|
| `main.py` | Création de l'application, création des tables et de l'admin au démarrage (lifespan), route `/` |
| `config.py` | Lecture des variables d'environnement (`pydantic-settings`) |
| `database.py` | Moteur, session, `Base` déclarative, dépendance `get_db` |
| `models.py` | Modèle `User` (table `users`) |
| `schemas.py` | `UserCreate`, `UserOut`, `Token` |
| `security.py` | Hachage bcrypt, création et décodage du JWT |
| `dependencies.py` | `get_current_user`, `require_admin`, alias `CurrentUser` / `AdminUser` / `DbSession` |
| `routers/auth.py` | `/auth/register`, `/auth/login` |
| `routers/users.py` | `/users/me`, `/users`, désactivation et suppression |

## Modèle de données

Table `users` : `id`, `email` (unique, indexé, stocké en minuscules), `full_name`, `hashed_password`, `role` (`user` ou `admin`), `is_active`, `created_at` (UTC).

## Flux d'authentification

1. `POST /auth/register` : validation Pydantic, vérification de l'unicité de l'e-mail, hachage bcrypt, insertion. Une course entre deux inscriptions identiques est rattrapée par la contrainte d'unicité (409).
2. `POST /auth/login` : recherche du compte, comparaison bcrypt, émission d'un JWT `{sub: email, exp}`.
3. Requête protégée : `OAuth2PasswordBearer` extrait le token, `decode_access_token` vérifie signature et expiration, puis l'utilisateur est rechargé en base. Un compte supprimé ou désactivé est refusé même avec un token encore valide.
4. Routes admin : `require_admin` renvoie 403 si le rôle n'est pas `admin`.

## Codes de réponse

| Code | Cas |
|---|---|
| 201 | Compte créé |
| 204 | Compte supprimé |
| 400 | Un admin vise son propre compte (suppression ou désactivation) |
| 401 | Identifiants faux, token absent, invalide, expiré, compte désactivé |
| 403 | Utilisateur sans rôle admin |
| 404 | Utilisateur introuvable |
| 409 | E-mail déjà utilisé |
| 422 | Données invalides (e-mail mal formé, mot de passe de moins de 8 caractères, etc.) |

## Limites connues

- Pas de rate limiting sur `/auth/login` (à ajouter avant une mise en production).
- Pas de révocation de token : un token reste valide jusqu'à expiration, sauf désactivation du compte.
- Pas de migrations (les tables sont créées par `create_all`) : Alembic serait nécessaire dès que le schéma évolue.
- SQLite convient au développement ; passer à PostgreSQL via `DATABASE_URL` pour la production.
