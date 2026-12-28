from app.models.jwt_table import jwtModel
from app.security import decode_token
from app.db.session import get_db
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt import InvalidTokenError
from app.models.user import userDetails


bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    token = credentials.credentials
    try:
        payload = decode_token(token)
        revoked = db.get(jwtModel, payload['jti'])
        if revoked is not None:
            raise HTTPException(401, 'Token has been revoked')
        user_id = payload.get("id")
        if not isinstance(user_id, str) or not user_id:
            raise HTTPException(401, 'Invalid token payload')

    except InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.get(userDetails, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user