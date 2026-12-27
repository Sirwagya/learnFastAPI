import json
from pathlib import Path
from app.routes.students import router as students_router
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from app.schemas.student import student as Student

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "dummy.json"

app = FastAPI(root_path= "/api/v1")
app.include_router(students_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"]

)


@app.get('/')
async def root():
    return {"msg": load_data()}
    
@app.get('/delete')
async def get_item( id: str | None = None, name: str | None = None):
    items = load_data()
    # for item in items.keys():
    #     if item == id:
    #         return {"msg": items[item]}
    for item in items.values():
        if item["name"] == name:
            return {"msg": item}

    raise HTTPException(status_code=404, detail="Item not found")
    
    
def load_data():
    with DATA_FILE.open("r") as file:
        return json.load(file)
        
@app.get("/paginate")
def paginate_response (
    page : int  = Query(1, ge = 1),
    size : int  = Query(2, ge = 2, le = 10) ) :

    data = load_data()

    stud = []
    for info in data.values():
        stud.append(info)
    
    start : int = (page - 1) * size
    end : int = start + size
    paginated_res = stud [start : end]
    total_len = len(stud)

    return {
        "page" : page,
        "size" : size,
        "total students" : total_len,
        "response" : paginated_res
    }
"""
name
age
course
phone
email
id
"""
@app.post("/add", status_code=201)
async def create_student(student: Student):
    try:
        data = load_data()
        data[str(student.id)] = student.model_dump(exclude={"grade"})

        with DATA_FILE.open("w") as file:
            json.dump(data, file, indent=4)
        
        return {
            "msg" : "data added successfully"
        }
    except Exception:
        raise HTTPException(status_code=422, detail="unable to create the log")


