import traceback
from pathlib import Path
from pydantic import BaseModel, field_validator
from datetime import  datetime, timezone
from contextlib import asynccontextmanager
from typing import Annotated, Generic, TypeVar
from fastapi import FastAPI, HTTPException, Depends, Response 
from dummy_data import get_campaigns
from sqlmodel import create_engine, SQLModel, Session, Field, select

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
                Campaign(name= "Midnight", due_date=datetime.now(timezone.utc))
            ])
            session.commit()
    yield

app = FastAPI(root_path="/api/v1", lifespan=lifespan)

data = get_campaigns()

@app.get("/")
async def root():
    return {"msg" : "This is the GET endpoint"}

@app.get("/campaigns", response_model=Response[list[Campaign]])
async def show_campaigns(session: SessionDep) :
    data = session.exec(select(Campaign)).all()
    return {"data" : data}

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
async def update_campaign (id : int, body: CampaignCreate, session: SessionDep):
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
async def update_campaign (id: int, session : SessionDep):
    data = session.get(Campaign, id)
    if not data :
         raise HTTPException(status_code = 404, detail = "Id not found")
    try:
        session.delete(data)
        session.commit()
        return {"msg" : "Deletion successful"}
    except Exception as exc:
        raise HTTPException(status_code = 500, detail = f"Delete failed: {exc}")
    
    






# pyrefly: ignore[parse-error]
"""
Campaigns
- id
- name
- due date
- created_at
"""