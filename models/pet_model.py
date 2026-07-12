from pydantic import BaseModel
from typing import Literal

class CategorySchema(BaseModel):
    id: int
    name: str

class TagSchema(BaseModel):
    id: int
    name: str

class PetSchema(BaseModel):
    id: int
    category: CategorySchema
    name: str
    photoUrls: list[str]
    tags: list[TagSchema]
    status: Literal["available", "pending", "sold"]
