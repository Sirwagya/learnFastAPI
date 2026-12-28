
from app.models.jwt_table import jwtModel
from datetime import datetime, timezone
from fastapi.security.http import HTTPAuthorizationCredentials
from app.schemas.jwt_class import TokenResponse, jwt_schema
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from uuid import uuid4
from app.db.session import get_db
from app.models.user import userDetails
from app.schemas.user import UserRegister, UserResponse, UserLogin
from app.security import hash_password, verify_password, create_token, decode_token
from app.dependecies import get_current_user, bearer_scheme

router = APIRouter(prefix='/auth', tags=['auth'])

@router.post("/register", response_model=UserResponse, status_code= 201)
def register(
    payload: UserRegister,
    db: Session = Depends(get_db)
    ):
    existing = db.execute(
        select(userDetails)
        .where(userDetails.email == payload.email)
        ).scalar_one_or_none()

    if existing is not None :
        raise HTTPException(409,"User already exists")

    password = hash_password(payload.password)
    newUser = userDetails(id= str(uuid4()), **payload.model_dump(exclude={"password"}),password=password)
    db.add(newUser)
    db.commit()
    db.refresh(newUser)
    return newUser
    

@router.post("/login", response_model=TokenResponse)
def login (
    payload : UserLogin,
    db : Session = Depends(get_db)
    ):
    existing = db.execute(
        select(userDetails)
        .where(userDetails.email == payload.email)
        ).scalar_one_or_none()

    if existing is None or not verify_password(payload.password, existing.password):
        raise HTTPException(401,"Email or Password is wrong")

    content = jwt_schema(id = existing.id, email = existing.email)
    token = create_token(content)
    return {'access_token': token, 'token_type': 'bearer'}

@router.post("/me", response_model=UserResponse)
def me(user : userDetails = Depends(get_current_user)):
    return user

@router.post("/logout", status_code=204)
def logout(
    credentials : HTTPAuthorizationCredentials = Depends(bearer_scheme),
    user : userDetails = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    payload = decode_token(credentials.credentials)
    exp = datetime.fromtimestamp(payload['exp'], tz=timezone.utc)
    revoked = jwtModel(jti = payload['jti'], exp = exp)
    db.add(revoked)
    db.commit()
    db.refresh(revoked)
    return {
        "Logged out successfully"
    }