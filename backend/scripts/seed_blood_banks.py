import asyncio
from datetime import datetime, timezone

from pymongo import UpdateOne

from app.database import emergencies_collection


blood_banks_collection = (
    emergencies_collection.database["blood_banks"]
)

BLOOD_GROUPS = [
    "A+", "A-", "B+", "B-",
    "AB+", "AB-", "O+", "O-"
]

FACILITIES = [
    {
        "bank_code": "DEMO001",
        "name": "AASRA Demo Blood Bank - Central",
        "area": "Central Indore",
        "location": {
            "latitude": 22.7196,
            "longitude": 75.8577
        },
        "stocks": [12, 3, 10, 2, 5, 1, 15, 2]
    },
    {
        "bank_code": "DEMO002",
        "name": "AASRA Demo Blood Bank - Vijay Nagar",
        "area": "Vijay Nagar",
        "location": {
            "latitude": 22.7533,
            "longitude": 75.8937
        },
        "stocks": [8, 2, 14, 3, 6, 2, 9, 1]
    },
    {
        "bank_code": "DEMO003",
        "name": "AASRA Demo Blood Bank - Bhawarkua",
        "area": "Bhawarkua",
        "location": {
            "latitude": 22.6925,
            "longitude": 75.8672
        },
        "stocks": [5, 1, 7, 2, 3, 1, 11, 2]
    },
    {
        "bank_code": "DEMO004",
        "name": "AASRA Demo Blood Bank - Rau",
        "area": "Rau",
        "location": {
            "latitude": 22.6390,
            "longitude": 75.8080
        },
        "stocks": [9, 2, 6, 1, 4, 1, 8, 2]
    },
    {
        "bank_code": "DEMO005",
        "name": "AASRA Demo Blood Bank - Palasia",
        "area": "Palasia",
        "location": {
            "latitude": 22.7240,
            "longitude": 75.8890
        },
        "stocks": [13, 3, 9, 2, 7, 1, 12, 3]
    }
]


async def main():

    operations = []
    now = datetime.now(timezone.utc)

    try:
        await blood_banks_collection.create_index(
            "demo_id",
            unique=True
        )

        for facility in FACILITIES:

            for index, blood_group in enumerate(BLOOD_GROUPS):

                document = {
                    "demo_id": (
                        f"{facility['bank_code']}_{blood_group}"
                    ),
                    "bank_code": facility["bank_code"],
                    "name": facility["name"],
                    "area": facility["area"],
                    "city": "Indore",
                    "country": "India",
                    "blood_group": blood_group,
                    "available_units": facility["stocks"][index],
                    "location": facility["location"],
                    "contact": "0000000000",
                    "source": "AASRA_SYNTHETIC_DATA",
                    "is_demo": True,
                    "availability_status": "DEMO_ONLY",
                    "last_updated": now
                }

                operations.append(
                    UpdateOne(
                        {"demo_id": document["demo_id"]},
                        {"$set": document},
                        upsert=True
                    )
                )

        result = await blood_banks_collection.bulk_write(
            operations,
            ordered=False
        )

        total = await blood_banks_collection.count_documents(
            {"is_demo": True}
        )

        print("\nBLOOD BANK SEEDING COMPLETED")
        print("Facilities:", len(FACILITIES))
        print("Blood groups:", len(BLOOD_GROUPS))
        print("Total records processed:", len(operations))
        print("Inserted:", result.upserted_count)
        print("Updated:", result.modified_count)
        print("Total demo records:", total)

    finally:
        blood_banks_collection.database.client.close()


if __name__ == "__main__":
    asyncio.run(main())
