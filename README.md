# API REST sécurisée avec FastAPI

API d'authentification et de gestion d'utilisateurs : inscription, connexion, mots de passe hachés (bcrypt), tokens JWT signés avec expiration, routes protégées, rôle administrateur. Documentation Swagger générée automatiquement.

**Stack :** Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2, SQLite, python-jose (JWT), bcrypt, Uvicorn.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows : copy .env.example .env
```

Éditer `.env` et définir une vraie `SECRET_KEY` :

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

| Variable | Rôle |
|---|---|
| `SECRET_KEY` | Clé de signature JWT (obligatoire) |
| `ALGORITHM` | Algorithme JWT (défaut `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Durée de vie du token (défaut `30`) |
| `DATABASE_URL` | Base de données (défaut `sqlite:///./app.db`) |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Optionnels : créent un administrateur au démarrage |

## Lancement

```bash
uvicorn app.main:app --reload
```

- Swagger : http://127.0.0.1:8000/docs
- ReDoc : http://127.0.0.1:8000/redoc

Les tables SQLite sont créées automatiquement au démarrage.

## Endpoints

| Méthode | Route | Accès | Description |
|---|---|---|---|
| GET | `/` | public | Vérifier que l'API fonctionne |
| POST | `/auth/register` | public | Créer un compte (JSON : `email`, `full_name`, `password`) |
| POST | `/auth/login` | public | Connexion, retourne un JWT (formulaire : `username` = e-mail, `password`) |
| GET | `/users/me` | token | Consulter son profil |
| GET | `/users` | admin | Lister les utilisateurs (`skip`, `limit`) |
| PATCH | `/users/{id}/deactivate` | admin | Désactiver un compte |
| DELETE | `/users/{id}` | admin | Supprimer un compte |

Les trois dernières routes sont des extensions administratives (non imposées par le cahier des charges).

### Exemple avec curl

```bash
curl -X POST localhost:8000/auth/register -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","full_name":"Alice","password":"Password123"}'

curl -X POST localhost:8000/auth/login -d "username=alice@example.com&password=Password123"

curl localhost:8000/users/me -H "Authorization: Bearer <access_token>"
```

Dans Swagger : bouton **Authorize**, saisir l'e-mail dans `username` et le mot de passe.

## Tests

```bash
pytest -v
```

Les 18 tests couvrent les scénarios du cahier des charges : inscription, e-mail en doublon, connexion valide/invalide, hachage en base, génération du JWT, accès avec token valide / absent / invalide / expiré / falsifié, droits administrateur, disponibilité de Swagger. Ils utilisent une base SQLite temporaire.

## Sécurité

- Mots de passe hachés avec bcrypt (jamais stockés ni renvoyés en clair), limités à 64 caractères (limite bcrypt : 72 octets).
- JWT signé (HS256) avec expiration ; signature et date vérifiées à chaque requête protégée.
- Même message d'erreur pour un compte inconnu et un mauvais mot de passe (pas d'énumération de comptes).
- Secrets uniquement dans `.env` (ignoré par git).

## Choix techniques

- `bcrypt` est utilisé directement plutôt que via Passlib, qui n'est plus compatible avec les versions récentes de bcrypt.
- La connexion utilise le formulaire OAuth2 standard pour que le bouton Authorize de Swagger fonctionne.

## Structure

```
app/
  main.py          # application, lifespan, création de l'admin
  config.py        # variables d'environnement (pydantic-settings)
  database.py      # moteur et session SQLAlchemy
  models.py        # modèle User
  schemas.py       # schémas Pydantic
  security.py      # hachage et JWT
  dependencies.py  # utilisateur courant, contrôle admin
  routers/auth.py, routers/users.py
tests/
```

## Documentation

- [Architecture](docs/architecture.md) : modules, modèle de données, flux JWT, codes de réponse, limites
- [Tests](docs/testing.md) : correspondance avec les scénarios du cahier des charges, test manuel Swagger
- [Déploiement](docs/deployment.md) : checklist de production, CI

## Preuves de tests

Lancer `pytest -v` et ajouter les captures d'écran (terminal et Swagger) au livrable.
