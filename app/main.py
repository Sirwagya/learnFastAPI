from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.students import router as students_router
from app.routes.auth import router as auth_router

app = FastAPI(root_path="/api/v1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
)

app.include_router(students_router)
app.include_router(auth_router)
