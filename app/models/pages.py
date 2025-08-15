from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Page(Base):
    __tablename__ = "pages"

    url: Mapped[str] = mapped_column(Text, primary_key=True, index=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    hash: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
