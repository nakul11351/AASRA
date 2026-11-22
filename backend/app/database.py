from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client = AsyncIOMotorClient(settings.MONGO_URI)

database = client[settings.DATABASE_NAME]

users_collection = database["users"]
patients_collection = database["patients"]
ambulances_collection = database["ambulances"]
hospitals_collection = database["hospitals"]
emergencies_collection = database["emergencies"]


async def initialize_database():

    await client.admin.command("ping")

    await users_collection.create_index(
        "email",
        unique=True
    )

    await patients_collection.create_index(
        "phone"
    )

    await ambulances_collection.create_index(
        "vehicle_number",
        unique=True
    )

    await emergencies_collection.create_index(
        [("priority", 1), ("created_at", 1)]
    )

    await emergencies_collection.create_index(
        "status"
    )


async def close_database():

    client.close()
