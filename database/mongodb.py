
import dns.resolver
from motor.motor_asyncio import AsyncIOMotorClient
from config import MONGO_URI

# Termux DNS workaround
resolver = dns.resolver.Resolver(configure=False)
resolver.nameservers = ["8.8.8.8", "1.1.1.1"]
dns.resolver.default_resolver = resolver

mongo = None
db = None


async def connect_db():
    global mongo, db

    if not MONGO_URI:
        print("WARNING: MongoDB URI missing")
        return

    mongo = AsyncIOMotorClient(
        MONGO_URI,
        serverSelectionTimeoutMS=15000
    )

    await mongo.admin.command("ping")
    db = mongo["ellichat"]

    print("MongoDB connected!")


async def close_db():
    global mongo
    if mongo:
        mongo.close()
        mongo = None
      
