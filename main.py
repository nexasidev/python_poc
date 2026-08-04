from contextlib import asynccontextmanager
from typing import Optional

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import FastAPI, HTTPException, Query, status
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from database import close_client, ensure_indexes, users_collection
from models import (
    StatsResponse,
    UserCreate,
    UserListResponse,
    UserResponse,
    UserUpdate,
)


def serialize_user(doc: dict) -> dict:
    doc["_id"] = str(doc["_id"])
    return doc


def parse_object_id(user_id: str) -> ObjectId:
    try:
        return ObjectId(user_id)
    except InvalidId as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user id",
        ) from exc


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await ensure_indexes()
    yield
    await close_client()


app = FastAPI(
    title="Python + MongoDB POC API",
    description="Demo API showing FastAPI, Pydantic validation, Motor, indexes, and aggregation.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.post(
    "/users",
    response_model=UserResponse,
    response_description="Create a new user",
    status_code=status.HTTP_201_CREATED,
)
async def create_user(user: UserCreate):
    user_dict = user.model_dump()
    try:
        result = await users_collection.insert_one(user_dict)
    except DuplicateKeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        ) from exc

    created = await users_collection.find_one({"_id": result.inserted_id})
    return serialize_user(created)


@app.get(
    "/users",
    response_model=UserListResponse,
    response_description="List users with optional filters and pagination",
)
async def get_users(
    role: Optional[str] = Query(None, description="Filter by role"),
    min_age: Optional[int] = Query(
        None, alias="minAge", ge=0, description="Minimum age (inclusive)"
    ),
    skill: Optional[str] = Query(None, description="Filter by skill in skills array"),
    skip: int = Query(0, ge=0, description="Number of documents to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max documents to return"),
):
    query: dict = {}
    if role:
        query["role"] = role
    if min_age is not None:
        query["age"] = {"$gte": min_age}
    if skill:
        query["skills"] = skill

    total = await users_collection.count_documents(query)
    cursor = users_collection.find(query).skip(skip).limit(limit)
    users = await cursor.to_list(length=limit)

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": [serialize_user(user) for user in users],
    }


@app.get(
    "/users/stats",
    response_model=StatsResponse,
    response_description="Aggregate user counts and average age by role",
)
async def get_user_stats():
    pipeline = [
        {
            "$group": {
                "_id": "$role",
                "count": {"$sum": 1},
                "avg_age": {"$avg": "$age"},
            }
        },
        {"$sort": {"count": -1}},
    ]
    rows = await users_collection.aggregate(pipeline).to_list(length=100)
    by_role = [
        {
            "role": row["_id"] or "unknown",
            "count": row["count"],
            "avg_age": round(float(row["avg_age"] or 0), 1),
        }
        for row in rows
    ]
    total_users = sum(item["count"] for item in by_role)
    return {"by_role": by_role, "total_users": total_users}


@app.get(
    "/users/{user_id}",
    response_model=UserResponse,
    response_description="Get a single user by id",
)
async def get_user(user_id: str):
    oid = parse_object_id(user_id)
    user = await users_collection.find_one({"_id": oid})
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return serialize_user(user)


@app.patch(
    "/users/{user_id}",
    response_model=UserResponse,
    response_description="Partially update a user",
)
async def update_user(user_id: str, payload: UserUpdate):
    oid = parse_object_id(user_id)
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided to update",
        )

    try:
        result = await users_collection.find_one_and_update(
            {"_id": oid},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )
    except DuplicateKeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        ) from exc

    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return serialize_user(result)


@app.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_description="Delete a user",
)
async def delete_user(user_id: str):
    oid = parse_object_id(user_id)
    result = await users_collection.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
