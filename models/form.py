from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column

from db import Base


class Form(Base):
    __tablename__ = 'forms'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    status: Mapped[str] = mapped_column(default='pending')

    name: Mapped[str]
    age: Mapped[int]
    town: Mapped[str | None]
    bio: Mapped[str]
    photo: Mapped[str]