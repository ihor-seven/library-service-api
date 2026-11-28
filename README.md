# Library Service API

Online management system for book borrowings: books inventory, users with JWT authentication, borrowings, Telegram notifications.

## Local setup

```bash
poetry install
cp .env.sample .env
# fill in .env: put a random SECRET_KEY (openssl rand -hex 32) and a database password
docker compose up -d db
poetry run python manage.py runserver
```

API documentation: http://127.0.0.1:8000/api/docs/swagger/

## Tests

```bash
poetry run pytest
```

## Users API

| Method and path | Description |
|---|---|
| `POST /api/users/` | Register with `{"email", "password"}` (optional `first_name`, `last_name`). Password: at least 8 characters, not too common or numeric. `is_staff` cannot be set |
| `POST /api/users/token/` | Get JWT `access` and `refresh` tokens with `{"email", "password"}` |
| `POST /api/users/token/refresh/` | Get a new `access` token with `{"refresh"}` |
| `GET /api/users/me/` 🔒 | Profile of the current user |
| `PUT`, `PATCH /api/users/me/` 🔒 | Update the profile (the password is optional) |

🔒 means the header `Authorization: Bearer <access_token>` is required.
In Swagger press **Authorize** and paste the `access` token (without the word `Bearer`).