from typing import List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ProfileSchema(BaseModel):
    city: Optional[str] = None
    remote: bool = False


class UserCreate(BaseModel):
    name: str = Field(min_length=1)
    role: str = Field(min_length=1)
    age: int = Field(ge=0, le=150)
    email: EmailStr
    status: str = "active"
    skills: List[str] = Field(default_factory=list)
    profile: Optional[ProfileSchema] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Jane Doe",
                "role": "Developer",
                "age": 30,
                "email": "jane@example.com",
                "status": "active",
                "skills": ["Python", "MongoDB"],
                "profile": {"city": "Hyderabad", "remote": True},
            }
        }
    )


class UserUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1)
    role: Optional[str] = Field(default=None, min_length=1)
    age: Optional[int] = Field(default=None, ge=0, le=150)
    email: Optional[EmailStr] = None
    status: Optional[str] = None
    skills: Optional[List[str]] = None
    profile: Optional[ProfileSchema] = None


class UserResponse(BaseModel):
    """Response model tolerates older/partial MongoDB documents."""

    id: str = Field(alias="_id")
    name: Optional[str] = None
    role: Optional[str] = None
    age: Optional[int] = None
    email: Optional[EmailStr] = None
    status: Optional[str] = "active"
    skills: List[str] = Field(default_factory=list)
    profile: Optional[ProfileSchema] = None

    model_config = ConfigDict(populate_by_name=True, extra="ignore")


class UserListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    items: List[UserResponse]


class RoleStats(BaseModel):
    role: str
    count: int
    avg_age: float


class StatsResponse(BaseModel):
    by_role: List[RoleStats]
    total_users: int
