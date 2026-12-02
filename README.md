# learnFastAPI

A **FastAPI** REST API for managing marketing campaigns, backed by **SQLite** and **SQLModel**, featuring full CRUD operations as well as **offset-based** and **cursor-based** pagination.

## Tech Stack

- **Framework:** FastAPI (`root_path="/api/v1"`)
- **ORM & Validation:** SQLModel + Pydantic v2
- **Database:** SQLite (`database.db`, auto-created and seeded on startup via FastAPI `lifespan`)
- **Language:** Python

## Project Structure

- `main.py` — FastAPI application, SQLite/SQLModel database setup, lifespan seeding, cursor encoding/decoding, pagination endpoints, and CRUD routes
- `requirements.txt` — Python dependencies (`fastapi`, `sqlmodel`, etc.)
- `database.db` — Local SQLite database generated at runtime

## Implementation Details

### 1. FastAPI & Lifespan Setup

The app initializes the SQLite schema on startup and seeds 20 sample `Campaign` records if the table is empty:

```python
app = FastAPI(root_path="/api/v1", lifespan=lifespan)
SessionDep = Annotated[Session, Depends(get_session)]
```

### 2. SQLite & SQLModel Configuration

Uses SQLite via SQLModel's `create_engine` with `check_same_thread=False` and dependency-injected `Session`s:

```python
sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{Path(__file__).parent / sqlite_file_name}"
engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})

class Campaign(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    due_date: datetime | None = Field(default=None, index=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=True,
        index=True,
    )
```

### 3. Offset Pagination (`GET /offset/campaigns`)

- **Query parameters:** `page` (`int >= 1`, default `1`), `page_size` (`int | None >= 1`, optional; returns all rows if omitted)
- **Implementation:** Computes total row count with `select(func.count()).select_from(Campaign)`, queries with `.order_by(col(Campaign.id)).offset((page - 1) * limit).limit(limit)`, and builds `next` and `prev` URLs.
- **Example response:**

```json
{
  "count": 20,
  "next": "http://127.0.0.1:8000/api/v1/offset/campaigns?page=2&page_size=5",
  "prev": null,
  "data": [
    {
      "id": 1,
      "name": "Summer Launch",
      "due_date": "2026-12-01T12:00:00Z",
      "created_at": "2026-12-01T12:00:00Z"
    }
  ]
}
```

### 4. Cursor Pagination (`GET /cursor/campaigns`)

- **Query parameters:** `cursor` (`str | None`, Base64 URL-safe encoded JSON `{"id": <int>}`), `page_size` (`int | None >= 1`, optional; returns all rows if omitted)
- **Implementation:**
  - `encode_cursor` / `decode_cursor` serialize and validate the cursor ID (returning `400 Invalid cursor` on malformed or non-integer payloads).
  - Queries `select(Campaign).order_by(col(Campaign.id)).where(col(Campaign.id) > cursor_id).limit(page_size + 1)` using a `page_size + 1` lookahead to detect whether a next page exists without a `COUNT(*)` query.
- **Example response:**

```json
{
  "next": "http://127.0.0.1:8000/api/v1/cursor/campaigns?cursor=eyJpZCI6IDV9&page_size=5",
  "data": [
    {
      "id": 1,
      "name": "Summer Launch",
      "due_date": "2026-12-01T12:00:00Z",
      "created_at": "2026-12-01T12:00:00Z"
    }
  ]
}
```

## All API Endpoints

All routes are served under `root_path="/api/v1"`:

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Health/welcome message |
| `GET` | `/offset/campaigns` | List campaigns with offset pagination (`page`, `page_size`) |
| `GET` | `/cursor/campaigns` | List campaigns with Base64 cursor pagination (`cursor`, `page_size`) |
| `GET` | `/campaigns/{id}` | Get a single campaign by ID (`404` if not found) |
| `POST` | `/campaigns` | Create a new campaign (`201 Created`) |
| `PUT` | `/campaigns/{id}` | Update a campaign's `name` and `due_date` (`404` if not found) |
| `DELETE` | `/campaigns/{id}` | Delete a campaign by ID (`404` if not found) |

## Setup & Running Locally

```bash
# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the development server
fastapi dev main.py
```

Once running, interactive Swagger docs are available at `http://127.0.0.1:8000/docs`.
