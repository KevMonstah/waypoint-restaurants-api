from pydantic import BaseModel, Field, field_validator
from typing import Optional, List

class IdeaBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=64)
    summary: str = Field(..., min_length=1)
    tags: List[str] = []

class IdeaCreate(IdeaBase):
    description: Optional[str] = None

# old way — triggers warning
#class IdeaResponse(IdeaBase):
#    id: str
#    description: Optional[str] = None
#
#    class Config:
#        from_attributes = True

# new way — no warning
from pydantic import ConfigDict

class IdeaResponse(IdeaBase):
    id: str
    model_config = ConfigDict(from_attributes=True)
