import json
from pathlib import Path

from fastapi import FastAPI, HTTPException

app = FastAPI(root_path= "/api/v1")


@app.get('/')
async def root():
    return {"msg": load_data()}
    
@app.get('/delete/{id}')
async def get_item(id: int):
    items = load_data()
    for item in items.values():
        if item["ID"] == id:
            return {"msg": item}

    raise HTTPException(status_code=404, detail="Item not found")
    
    
def load_data():
    file_path = Path(__file__).with_name("dummy.json")
    with file_path.open("r") as file:
        return json.load(file)
        