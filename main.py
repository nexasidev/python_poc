from fastapi import FastAPI, Query
from typing import List, Optional
from database import users_collection
from models import UserSchema

app = FastAPI(title="MongoDB POC API")

@app.post("/users", response_description="Add new user", status_code=201)
async def create_user(user: UserSchema):
    # Convert Pydantic model to a dictionary
    user_dict = user.model_dump()
    
    # Insert into MongoDB (this automatically adds an '_id' key to user_dict)
    new_user = await users_collection.insert_one(user_dict)
    
    # Convert the ObjectId to a string so FastAPI can serialize it to JSON
    user_dict["_id"] = str(user_dict["_id"])
    
    return user_dict


@app.get("/users", response_description="List all users")
async def get_users(
    role: Optional[str] = Query(None, description="Filter by user role"),
    minAge: Optional[int] = Query(None, description="Filter by minimum age")
):
    # Build the MongoDB filter object dynamically based on provided query params
    query = {}
    if role:
        query["role"] = role
    if minAge:
        query["age"] = {"$gt": minAge}

    # Fetch data asynchronously
    cursor = users_collection.find(query)
    users = await cursor.to_list(length=100)
    
    # Convert MongoDB ObjectIds to strings for JSON serialization
    for user in users:
        user["_id"] = str(user["_id"])
        
    return users