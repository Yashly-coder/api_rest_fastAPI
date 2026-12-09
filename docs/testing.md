# Tests

```bash
pytest -v
```

Les tests utilisent une base SQLite temporaire et des variables d'environnement définies dans `tests/conftest.py`. Le compte administrateur de test (`admin@example.com` / `AdminPass123`) n'existe que pendant les tests. Aucune donnée réelle n'est utilisée.

## Correspondance avec le cahier des charges (section 12)

| # | Scénario | Test |
|---|---|---|
| 1 | Inscription d'un nouvel utilisateur | `test_register_success` |
| 2 | E-mail déjà utilisé | `test_register_duplicate_email` |
| 3 | Connexion avec identifiants corrects | `test_login_success_returns_jwt` |
| 4 | Mot de passe incorrect | `test_login_wrong_password`, `test_login_unknown_user` |
| 5 | Mot de passe stocké haché | `test_password_is_hashed_in_db` |
| 6 | Génération du JWT | `test_login_success_returns_jwt` |
| 7 | Route protégée avec token valide | `test_me_with_valid_token` |
| 8 | Route protégée sans token | `test_me_without_token`, `test_list_users_requires_token` |
| 9 | Token invalide ou expiré | `test_me_with_invalid_token`, `test_me_with_expired_token`, `test_me_with_tampered_token` |
| 10 | Swagger | `test_swagger_docs_available` |

Tests supplémentaires : validation des entrées, interdiction de `/users` pour un utilisateur simple, gestion des comptes par l'admin, protection contre l'auto-suppression.

## Test manuel via Swagger

1. Lancer `uvicorn app.main:app --reload` et ouvrir http://127.0.0.1:8000/docs.
2. `POST /auth/register` : créer un compte.
3. Cliquer sur **Authorize**, saisir l'e-mail dans `username` et le mot de passe.
4. `GET /users/me` : le profil est retourné. Après **Logout**, la même route renvoie 401.

Captures à joindre au livrable : résultat de `pytest -v`, page `/docs`, réponse de `/users/me` avec et sans token.
