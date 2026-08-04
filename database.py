import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME")

if not MONGO_URI:
    raise RuntimeError("MONGODB_URI is not set. Copy .env.example to .env and configure it.")
if not DATABASE_NAME:
    raise RuntimeError("DATABASE_NAME is not set. Copy .env.example to .env and configure it.")

client = AsyncIOMotorClient(MONGO_URI)
db = client[DATABASE_NAME]
users_collection = db.get_collection("users")


async def _drop_email_indexes() -> None:
    indexes = await users_collection.index_information()
    for name in ("email_1", "email_unique_partial"):
        if name in indexes:
            await users_collection.drop_index(name)


async def _dedupe_emails() -> None:
    """Keep one document per email; delete older duplicates so unique index can build."""
    pipeline = [
        {"$match": {"email": {"$type": "string"}}},
        {
            "$group": {
                "_id": "$email",
                "ids": {"$push": "$_id"},
                "count": {"$sum": 1},
            }
        },
        {"$match": {"count": {"$gt": 1}}},
    ]
    async for row in users_collection.aggregate(pipeline):
        # Keep the first id, remove the rest
        ids_to_delete = row["ids"][1:]
        result = await users_collection.delete_many({"_id": {"$in": ids_to_delete}})
        print(
            f"[startup] Removed {result.deleted_count} duplicate user(s) "
            f"for email={row['_id']!r}"
        )


async def ensure_indexes() -> None:
    """Create indexes used by the POC demos (unique email, role filter)."""
    await _drop_email_indexes()
    await _dedupe_emails()

    await users_collection.create_index(
        "email",
        unique=True,
        name="email_unique_partial",
        partialFilterExpression={"email": {"$type": "string"}},
    )
    await users_collection.create_index("role")


async def close_client() -> None:
    client.close()
