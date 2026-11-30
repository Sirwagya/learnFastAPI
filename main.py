from requests import status_codes
from typing import Any
from random import randint
from fastapi import FastAPI, HTTPException, Request, Response

from dummy_data import get_campaigns

app = FastAPI(root_path="/api/v1")

data = get_campaigns()

@app.get("/")
async def root():
    return {"msg" : "This is the GET endpoint"}

@app.get("/campaigns")
async def read_campaigns():
    return {"data" : data}

@app.get("/campaigns/{id}")
async def get_camp(id: int):
    for dic in data:
        if dic.get("id") == id:
            return {"campaign": dic}
    raise HTTPException(status_code=404, detail="Id not found")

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