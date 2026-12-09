# Déploiement

## Checklist avant production

- `SECRET_KEY` unique, générée aléatoirement, jamais commitée.
- HTTPS devant l'API (reverse proxy).
- Remplacer SQLite par PostgreSQL et ajouter Alembic pour les migrations.
- Ajouter un rate limiting sur `/auth/login`.
- Changer ou supprimer `ADMIN_PASSWORD` après le premier démarrage (le compte est créé une seule fois).

## Intégration continue

`.github/workflows/ci.yml` installe les dépendances et lance `pytest` à chaque pull request et à chaque push sur `main`.
