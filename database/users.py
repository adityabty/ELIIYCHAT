
from database.mongodb import db


async def save_user(user):
    if db is None or user is None:
        return

    await db.users.update_one(
        {"_id": user.id},
        {"$set": {
            "name": user.full_name,
            "username": user.username
        }},
        upsert=True
    )


async def total_users():
    if db is None:
        return 0
    return await db.users.count_documents({})
  
