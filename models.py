from sqlalchemy.orm import Mapped, mapped_column
from database import Base
from sqlalchemy import String, Boolean


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String[255], unique=True, nullable=False, index=True)
    username : Mapped[str] = mapped_column(String[50], unique=True, nullable=False)
    hashed_password : Mapped[str] = mapped_column(String[255], unique=True, nullable=False)
    is_admin : Mapped[bool] = mapped_column(Boolean, default=False)
    is_active : Mapped[bool] = mapped_column(Boolean, default=True)
    
