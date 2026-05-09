from pydantic import BaseModel
from typing import Optional, Dict, Any

class ReadingItemBase(BaseModel):
    title: str
    type: Optional[str] = None
    author: Optional[str] = None
    status: Optional[str] = "to-read"
    rating: Optional[int] = None
    url: Optional[str] = None
    extra_data: Optional[Dict[str, Any]] = None

class ReadingItemCreate(ReadingItemBase):
    pass

class ReadingItemUpdate(ReadingItemBase):
    title: Optional[str] = None

class ReadingItem(ReadingItemBase):
    id: int

    class Config:
        from_attributes = True
