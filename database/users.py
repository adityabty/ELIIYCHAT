from database import mongodb


async def save_user(user):
    if mongodb.db is None or user is None:
        return

    await mongodb.db.users.update_one(
        {"_id": user.id},
        {"$set": {
            "name": user.full_name,
            "username": user.username
        }},
        upsert=True
    )


async def total_users():
    if mongodb.db is None:
        return 0
    return await mongodb.db.users.count_documents({})
