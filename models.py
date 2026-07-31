from pydantic import BaseModel, Field, EmailStr
from typing import Optional

# This defines what the incoming request body should look like
class UserSchema(BaseModel):
    name: str
    role: str
    age: int
    status: str = "active" # Default value
    email: str

    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "name": "Jane Doe",
                "role": "Developer",
                "age": 30,
                "status": "active",
                "email": "jane@example.com"
            }
        }