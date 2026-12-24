import base64
import binascii
from fastapi.params import Query
import traceback
from pathlib import Path
from pydantic import BaseModel, field_validator
from datetime import  datetime, timezone
from contextlib import asynccontextmanager
from typing import Annotated, Generic, TypeVar, Optional
from fastapi import FastAPI, HTTPException, Depends, Request
from sqlmodel import create_engine, SQLModel, Session, Field, select, func, col
import json

class Campaign(SQLModel, table = True ) :
    id : int | None = Field (default = None , primary_key = True)
    name : str = Field(index=True)
    due_date : datetime | None = Field(default = None, index = True)
    created_at : datetime = Field(default_factory= lambda:datetime.now(timezone.utc), nullable=True,index = True)

    @field_validator("due_date", mode="after")
    @classmethod
    def assume_utc(cls, value: datetime | None) -> datetime | None :
        if value is not None and value.utcoffset() is None :
            return value.replace(tzinfo=timezone.utc)
        return value


T = TypeVar("T")
class Response(BaseModel, Generic[T]) :
    data : T

class CampaignCreate(SQLModel) :
    name : str
    due_date : datetime | None = None

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{Path(__file__).parent / sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args= connect_args)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

@asynccontextmanager
async def lifespan(app: FastAPI) :
    create_db_and_tables()
    with Session(engine) as session :
        if not session.exec(select(Campaign)).first() :
            session.add_all([
                Campaign(name= "Summer Launch", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Midnight", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Black Friday Push", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Holiday Wishlist", due_date=datetime.now(timezone.utc)),
                Campaign(name= "New Year Countdown", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Spring Refresh", due_date=datetime.now(timezone.utc)),
                Campaign(name= "April Fools Flash Sale", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Back to School", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Autumn Bundle", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Anniversary Blowout", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Winter Warmup", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Valentine's Special", due_date=datetime.now(timezone.utc)),
                Campaign(name= "St. Patrick's Steal", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Easter Eggstravaganza", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Mother's Day Picks", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Father's Day Finds", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Independence Sale", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Halloween Haunt", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Singles' Day Drop", due_date=datetime.now(timezone.utc)),
                Campaign(name= "Cyber Monday Madness", due_date=datetime.now(timezone.utc))
            ])
            session.commit()
    yield

app = FastAPI(root_path="/api/v1", lifespan=lifespan)

@app.get("/")
async def root():
    return {"msg" : "This is the GET endpoint"}


class paginatedResponse (BaseModel, Generic[T]):
    data : T
    next : Optional[str]
    prev : Optional[str]
    count : int
class paginatedResponseCursor (BaseModel, Generic[T]):
    data : T
    next : Optional[str]

def totalCount (session : SessionDep) :
    count = session.exec(select(func.count()).select_from(Campaign)).one()
    return count


@app.get("/offset/campaigns", response_model=paginatedResponse[list[Campaign]])
async def show_campaigns_offset(
    request: Request,
    session: SessionDep,
    # pyrefly: ignore[bad-function-definition]
    page: int = Query(1, ge=1),
    # pyrefly: ignore[bad-function-definition]
    page_size: int | None = Query(None, ge=1),
):
    total = totalCount(session)

    if page_size is None:
        data = session.exec(select(Campaign).order_by(col(Campaign.id))).all()
        return {
            "count": total,
            "next": None,
            "prev": None,
            "data": data,
        }

    limit = page_size
    offset = (page - 1) * limit
    data = session.exec(
        select(Campaign).order_by(col(Campaign.id)).offset(offset).limit(limit)
    ).all()

    base_url = str(request.url).split("?")[0]

    next_url = (
        f"{base_url}?page={page + 1}&page_size={limit}"
        if offset + limit < total
        else None
    )
    prev_url = (
        f"{base_url}?page={page - 1}&page_size={limit}"
        if page > 1
        else None
    )

    return {
        "count": total,
        "next": next_url,
        "prev": prev_url,
        "data": data,
    }

def encode_cursor(value) :
    raw = json.dumps({"id" : value})
    return base64.urlsafe_b64encode(raw.encode()).decode()

def decode_cursor(cursor: str) -> int:
    try:
        raw = base64.urlsafe_b64decode(cursor.encode()).decode()
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            raise ValueError("cursor payload is not a dict")
        cursor_id = payload.get("id")
        if isinstance(cursor_id, bool) or not isinstance(cursor_id, int) or cursor_id < 0:
            raise ValueError("cursor id is not a non-negative int")
        return cursor_id
    except (ValueError, binascii.Error, json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(status_code=400, detail="Invalid cursor")

@app.get("/cursor/campaigns", response_model=paginatedResponseCursor[list[Campaign]])
async def show_campaigns_cursor(
    request: Request,
    session: SessionDep,
    # pyrefly: ignore[bad-function-definition]
    cursor: Optional[str] = Query(None),
    # pyrefly: ignore[bad-function-definition]
    page_size: int | None = Query(None, ge=1),
):
    cursor_id = 0

    if cursor is not None:
        cursor_id = decode_cursor(cursor)
    base_query = select(Campaign).order_by(col(Campaign.id)).where(col(Campaign.id) > cursor_id)
    base_url = str(request.url).split("?")[0]

    if page_size is None:
        data = session.exec(base_query).all()
        return {
            "next": None,
            "data": data,
        }

    rows = session.exec(base_query.limit(page_size + 1)).all()
    has_next = len(rows) > page_size
    data = rows[:page_size]
    next_url = (
        f"{base_url}?cursor={encode_cursor(data[-1].id)}&page_size={page_size}"
        if has_next and data
        else None
    )

    return {
        "next": next_url,
        "data": data,
    }

@app.get("/campaigns/{id}", response_model=Response[Campaign])
async def get_camp(id: int, session: SessionDep):
    data = session.get(Campaign, id)
    if not data:
        raise HTTPException(status_code=404, detail="Id not found")
    return {"data" : data}


@app.post("/campaigns", status_code=201, response_model=Response[Campaign])
async def create_campaign (body: CampaignCreate, session: SessionDep) :
    try :
        campaign = Campaign.model_validate(body)
        session.add(campaign)
        session.commit()
        session.refresh(campaign)
        return {"data" : campaign}
    except Exception as exc :
        traceback.print_exc()
        raise HTTPException (status_code = 500, detail=  f"Object creation failed: {exc}")
    

@app.put("/campaigns/{id}", response_model=Response[Campaign])
async def update_campaign (id : int,
                            body: CampaignCreate, 
                            session: SessionDep):
    data = session.get(Campaign, id)
    if not data :
        raise HTTPException(status_code = 404, detail = "Id not found")
    try :
        campaign = Campaign.model_validate(body)
        data.name = campaign.name
        data.due_date = campaign.due_date
        session.commit()
        session.refresh(data)
        return {"data" : data}
    except Exception as exc :
        raise HTTPException(status_code = 500, detail = f"Update failed: {exc}")
            

@app.delete("/campaigns/{id}", status_code= 200)
async def delete_campaign (
        id: int,
        session : SessionDep
        ):
    data = session.get(Campaign, id)
    if not data :
         raise HTTPException(status_code = 404, detail = "Id not found")
    try:
        session.delete(data)
        session.commit()
        return {"msg" : "Deletion successful"}
    except Exception as exc:
        raise HTTPException(status_code = 500, detail = f"Delete failed: {exc}")





"""
Campaigns
- id
- name
- due date
- created_at
"""