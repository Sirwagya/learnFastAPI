from app.models.base import Base
from sqlalchemy.orm import Mapped, mapped_column
class StudentTable(Base):
    __tablename__ = "students"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    age: Mapped[int]
    marks: Mapped[int]
    course: Mapped[str]
    phone: Mapped[str] = mapped_column(unique=True)
    email: Mapped[str | None] = mapped_column(unique=True)


