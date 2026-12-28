from pydantic import BaseModel, Field, EmailStr

class jwt_schema (BaseModel) :
    id : str = Field (...)
    email : EmailStr = Field(...)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'