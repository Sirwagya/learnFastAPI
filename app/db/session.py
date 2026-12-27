from dotenv import load_dotenv
import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.models.student import Base
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL is None:
    raise ValueError("DATABASE_URL is not set")


engine = create_engine(DATABASE_URL)

with engine.connect() as conn:
    version = conn.execute(text("SELECT VERSION()")).scalar()

print(str(version).split(",")[0])



Base.metadata.create_all(bind=engine)
SessionLocal = sessionmaker(bind=engine)