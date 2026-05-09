from sqlalchemy import Column, Integer, String, JSON
from .database import Base

class ReadingItem(Base):
    __tablename__ = "reading_items"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    type = Column(String, nullable=True)
    author = Column(String, nullable=True)
    status = Column(String, default="to-read") # to-read, reading, completed
    rating = Column(Integer, nullable=True)
    url = Column(String, nullable=True)
    extra_data = Column(JSON, nullable=True)
