from app.models.base import Base
from sqlalchemy.orm import Mapped, mapped_column

class userDetails(Base):
    __tablename__ = "users"
    id : Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    email : Mapped[str] = mapped_column(nullable= False, unique=True)
    password : Mapped[str] = mapped_column(nullable=False)