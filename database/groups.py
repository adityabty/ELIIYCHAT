from telegram.constants import ChatType
from database import mongodb


async def save_group(chat):
    if mongodb.db is None or chat is None:
        return

    if chat.type not in (ChatType.GROUP, ChatType.SUPERGROUP):
        return

    await mongodb.db.groups.update_one(
        {"_id": chat.id},
        {"$set": {
            "title": chat.title,
            "type": chat.type
        }},
        upsert=True
    )


async def total_groups():
    if mongodb.db is None:
        return 0
    return await mongodb.db.groups.count_documents({})
