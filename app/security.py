from uuid import uuid4
from datetime import datetime, timedelta, timezone
import bcrypt
from app.schemas.jwt_class import jwt_schema
import jwt
from dotenv import load_dotenv
import os

load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET")
if JWT_SECRET is None :
    raise ValueError("JWT Secret not set")

def create_token(
    content : jwt_schema,
    algorithm : str = "HS256",
    secret : str | None = JWT_SECRET,
    expires_in : timedelta = timedelta(minutes=30),
    ):

    now = datetime.now(timezone.utc)
    payload = content.model_dump()
    payload["iat"] = now
    payload["exp"] = now + expires_in
    payload["jti"] = str(uuid4())

    token = jwt.encode(payload=payload,key=secret,algorithm=algorithm)
    return token

def hash_password(password :str) -> str :
    raw = password.encode("utf-8")
    if len(raw) > 72:
        raise ValueError("Max 72 Bytes")
    hashed = bcrypt.hashpw(raw,bcrypt.gensalt())
    return hashed.decode("ascii")

def verify_password(password: str, hashed: str) -> bool:
    raw = password.encode('utf-8')
    if len(raw) > 72:
        return False
    return bcrypt.checkpw(raw, hashed.encode('utf-8'))

def decode_token(token: str) -> dict:
    return jwt.decode(
        token,
        JWT_SECRET,
        algorithms=['HS256'],
        options={'require': ['exp', 'iat', 'id', 'email','jti']}
    )




