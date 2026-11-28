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