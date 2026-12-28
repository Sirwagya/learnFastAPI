# learnFastAPI

A students CRUD API built while learning FastAPI: FastAPI + SQLAlchemy 2.0 + PostgreSQL, run with Docker Compose.

## Stack

- FastAPI
- SQLAlchemy 2.0 (typed `Mapped` models)
- Pydantic v2 (validation, `EmailStr`, a computed `grade`)
- PostgreSQL 16
- Docker Compose

## Layout

```
app/
  main.py               app setup, CORS, router mounting
  db/session.py         engine, session factory, table creation
  models/student.py     StudentTable, the SQLAlchemy model
  schemas/student.py    request/response schemas and the grade rule
  routes/students.py    the CRUD routes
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

`app/db/session.py` reads one variable, `DATABASE_URL`, and raises `ValueError: DATABASE_URL is not set` if it is missing.

| Where | Value |
| :--- | :--- |
| inside Docker Compose | `postgresql+psycopg://postgres:postgres@db:5432/StudentDB`, set in `docker-compose.yml` |
| on the host with `uvicorn app.main:app` | `postgresql+psycopg://postgres:postgres@localhost:15432/StudentDB` |

`.env` is git-ignored. `.env.example` shows the shape.

## Endpoints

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
- No tests yet.
