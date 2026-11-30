from pydantic import BaseModel
from datetime import date, datetime, timezone
from contextlib import asynccontextmanager
from typing import Any, Annotated
from random import randint
from fastapi import FastAPI, HTTPException, Request, Response, Depends
from dummy_data import get_campaigns
from sqlmodel import create_engine, SQLModel, Session, Field, select

class Campaign(SQLModel, table = True ) :
    id : int | None = Field (default = None , primary_key = True)
    name : str = Field(index=True)
    due_date : datetime | None = Field(default = None, index = True)
    created_at : datetime = Field(default_factory= lambda:datetime.now(timezone.utc), nullable=True,index = True)

class campaignsResponse(BaseModel) :
    campaigns : list[Campaign]

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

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

@app.get("/campaigns", response_model=campaignsResponse)
async def show_campaigns(session: SessionDep) :
    data = session.exec(select(Campaign)).all()
    return {"campaigns" : data}

# @app.get("/campaigns")
# async def read_campaigns():
#     return {"data" : data}

@app.get("/campaigns/{id}")
async def get_camp(id: int, session: SessionDep):
    data = session.get(Campaign, id)
    if not data:
        raise HTTPException(status_code=404, detail="Id not found")
    return {"campaigns" : data}

@app.post("/campaigns") 
async def create_campaign (body: dict[str, Any]) :
    

    new = Any =  {
        "id" : randint(11, 1000),
        "name" : body.get("name"),
        "due_date": body.get("due_date"),
        "created_at": body.get("created_at")
    }

    data.append(new)

    return {"msg" : "campaign added successfully"}

@app.put("/campaigns/{id}")
async def update_campaign (id : int, body: dict [str, Any]):
    for index, campaign in enumerate (data) :
        if campaign.get("id") == id :
            updated = Any =  {
                "id" : id,
                "name" : body.get("name"),
                "due_date": campaign.get("due_date"),
                "created_at": campaign.get("created_at")
            }

            data[index] = updated

            return {"msg" : "data patched successfully"}
    
    raise HTTPException(status_code = 404, detail = "Id not found" )
        

@app.delete("/campaigns/{id}")
async def update_campaign (id: int):
    for index, campaign in enumerate (data) :
        if campaign.get("id") == id :
            
            data.pop(index)

            return Response(status_code=200, content= "Deleted successfully")
    
    raise HTTPException(status_code = 404, detail = "Id not found" )
    
    






# pyrefly: ignore[parse-error]
"""
Campaigns
- id
- name
- due date
- created_at
"""