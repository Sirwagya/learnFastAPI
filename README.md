# learnFastAPI

A students CRUD API with JWT authentication, built while learning FastAPI: FastAPI + SQLAlchemy 2.0 + PostgreSQL, run with Docker Compose.

## Stack

- FastAPI
- SQLAlchemy 2.0 (typed `Mapped` models)
- Pydantic v2 (validation, `EmailStr`, a computed `grade`)
- PostgreSQL 16
- Docker Compose
- PyJWT (HS256 access tokens) and bcrypt (password hashing)
- python-dotenv (`DATABASE_URL`, `JWT_SECRET`)

## Layout

```
app/
  main.py               app setup, CORS, router mounting
  db/session.py         engine, session factory, table creation
  security.py           password hashing, JWT create/decode
  dependecies.py        bearer scheme and get_current_user (filename as typed)
  models/
    student.py          StudentTable, the SQLAlchemy model
    user.py             userDetails, the users table
    jwt_table.py        jwtModel, the revoked_tokens table
  schemas/
    student.py          request/response schemas and the grade rule
    user.py             register/login/response schemas
    jwt_class.py        JWT payload and token response schemas
  routes/
    students.py         the CRUD routes
    auth.py             register, login, me, logout
scripts/
  json_file_endpoints.py  the first version of the API, a JSON file instead of a database
  playground.py           scratch queries against the database
  main_legacy.py          an earlier campaign/pagination app, kept as an archive
  dummy_data.py           writes data/dummy.json
data/
  dummy.json            sample students used by the JSON-file version
```

## Run it

Docker Compose is the supported path, because the app needs PostgreSQL and `app/db/session.py` connects at import time.

```bash
docker compose up --build
```

That starts Postgres on host port `15432` and the API on `http://localhost:8000`. Tables are created on startup.

- API docs: http://localhost:8000/docs
- Database shell from the host: `psql -h localhost -p 15432 -U postgres -d StudentDB`

## Configuration

Two variables, both read from the environment (`.env` via `load_dotenv()`):

- `app/db/session.py` reads `DATABASE_URL` and raises `ValueError: DATABASE_URL is not set` if it is missing.
- `app/security.py` reads `JWT_SECRET` and raises `ValueError: JWT Secret not set` if it is missing.

| Where | Value |
| :--- | :--- |
| `DATABASE_URL` inside Docker Compose | `postgresql+psycopg://postgres:postgres@db:5432/StudentDB`, set in `docker-compose.yml` |
| `DATABASE_URL` on the host with `uvicorn app.main:app` | `postgresql+psycopg://postgres:postgres@localhost:15432/StudentDB` |
| `JWT_SECRET` | any strong random string; signs and verifies the JWTs |

`.env` is git-ignored. `.env.example` shows the shape.

## Auth flow

1. `POST /auth/register` with `name`, `email`, `password` -> `201`. Passwords are bcrypt-hashed (max 72 bytes); `409` if the email exists.
2. `POST /auth/login` with `email`, `password` -> `401` on bad credentials, otherwise `{"access_token": "...", "token_type": "bearer"}`.
3. Send the token as `Authorization: Bearer <token>` to protected routes. Tokens are HS256, expire in 30 minutes, and carry `id`, `email`, `iat`, `exp`, `jti`.
4. `POST /auth/logout` revokes the token: its `jti` is stored in `revoked_tokens`, and `get_current_user` rejects any token whose `jti` is revoked.

```bash
# register
curl -X POST http://localhost:8000/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"name": "Sirwagya", "email": "sirwagya@example.com", "password": "secret123"}'

# login
curl -X POST http://localhost:8000/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email": "sirwagya@example.com", "password": "secret123"}'
```

```json
{"access_token":"<jwt>","token_type":"bearer"}
```

## Endpoints

### Auth

| Method | Path | Description |
| :--- | :--- | :--- |
| `POST` | `/auth/register` | Create a user, `201`, `409` if the email exists |
| `POST` | `/auth/login` | Log in, returns a bearer token, `401` on bad credentials |
| `POST` | `/auth/me` | Current user from the bearer token, `401` if invalid/revoked |
| `POST` | `/auth/logout` | Revoke the current bearer token, `204` |

### Students

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/students/` | List all students |
| `GET` | `/students/{student_id}` | One student, `404` if missing |
| `POST` | `/students/` | Create a student, `201`, `409` if the id already exists |
| `PUT` | `/students/{student_id}` | Update the fields you send, `404` if missing |
| `DELETE` | `/students/{student_id}` | Delete a student, `204`, `404` if missing |

Request body: `id` (int), `name` (letters only, 2+ chars, title-cased), `age` (1-99), `marks` (0-100), `course` (defaults to `Python`), `phone` (unique, and the table makes it not-null, so always send it), `email` (unique, optional, must be a valid address). Responses return the stored columns.

Create one:

```bash
curl -X POST http://localhost:8000/students/ \
  -H 'Content-Type: application/json' \
  -d '{"id": 1, "name": "Sirwagya", "age": 20, "marks": 92, "phone": "916392166167", "email": "sirwagya@example.com"}'
```

```json
{"id":1,"name":"Sirwagya","age":20,"marks":92,"course":"Python","phone":"916392166167","email":"sirwagya@example.com"}
```

## Notes

- `app/main.py` mounts the router with `root_path="/api/v1"`. Routes are served at the paths in the table above; the prefix only shows up in the URLs the OpenAPI schema advertises.
- The `/students` routes are not protected yet — no `get_current_user` dependency on them. Only `/auth/me` and `/auth/logout` require a token today.
- `docker-compose.yml` does not pass `JWT_SECRET` to the api container; the app picks it up from `.env`, which the Dockerfile copies into the image via `COPY . .`. Fine for learning, but don't bake real secrets into images.
- No tests yet.
