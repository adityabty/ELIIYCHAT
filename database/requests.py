from database.mongodb import db


async def save_join_request(user_id, chat_id, name):
    if db is None:
        return

    await db.join_requests.update_one(
        {"_id": f"{chat_id}:{user_id}"},
        {
            "$set": {
                "user_id": user_id,
                "chat_id": chat_id,
                "name": name,
                "notified": False
            }
        },
        upsert=True
    )


async def pending_requests(user_id):
    if db is None:
        return []

    cursor = db.join_requests.find({
        "user_id": user_id,
        "notified": False
    })

    return await cursor.to_list(length=100)


async def mark_notified(request_id):
    if db is not None:
        await db.join_requests.update_one(
            {"_id": request_id},
            {"$set": {"notified": True}}
        )
