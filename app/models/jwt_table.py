from datetime import datetime
from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base

class jwtModel(Base):
    __tablename__ = 'revoked_tokens'

    jti: Mapped[str] = mapped_column(primary_key=True)
    exp: Mapped[datetime] = mapped_column(DateTime(timezone=True))