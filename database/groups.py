
from database.mongodb import db


async def save_group(chat):
    if db is None or chat is None:
        return

    await db.groups.update_one(
        {"_id": chat.id},
        {"$set": {
            "title": chat.title,
            "type": chat.type
        }},
        upsert=True
    )


async def total_groups():
    if db is None:
        return 0
    return await db.groups.count_documents({})
  
