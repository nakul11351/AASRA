import math
import re

from datetime import datetime, timezone

from bson import ObjectId

from fastapi import HTTPException

from app.services.operational_collections import (
    medical_suppliers_collection,
    medical_inventory_collection,
    medical_requests_collection,
)


def get_user_id(user):

    if isinstance(user, dict):

        value = user.get("_id") or user.get("id")

    else:

        value = getattr(user, "_id", None)

        if value is None:
            value = getattr(user, "id", None)

    if value is None:
        raise HTTPException(
            status_code=401,
            detail="User identity unavailable"
        )

    return str(value)


def haversine_distance(
    lat1,
    lon1,
    lat2,
    lon2
):

    radius = 6371

    dlat = math.radians(lat2 - lat1)

    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        +
        math.cos(math.radians(lat1))
        *
        math.cos(math.radians(lat2))
        *
        math.sin(dlon / 2) ** 2
    )

    return 2 * radius * math.asin(
        math.sqrt(a)
    )


async def create_supplier(
    name,
    address,
    contact,
    location,
    city="Indore"
):

    document = {

        "name": name,

        "address": address,

        "contact": contact,

        "location": location,

        "city": city,

        "status": "ACTIVE",

        "created_at": datetime.now(timezone.utc)

    }

    result = await medical_suppliers_collection.insert_one(
        document
    )

    return str(result.inserted_id)


async def add_inventory(
    supplier_id,
    medicine_name,
    quantity_available,
    unit,
    prescription_required
):

    if not ObjectId.is_valid(supplier_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid supplier ID"
        )

    supplier = await medical_suppliers_collection.find_one({

        "_id": ObjectId(supplier_id),

        "status": "ACTIVE"

    })

    if not supplier:

        raise HTTPException(
            status_code=404,
            detail="Active supplier not found"
        )

    document = {

        "supplier_id": supplier["_id"],

        "supplier_name": supplier["name"],

        "medicine_name": medicine_name,

        "medicine_name_normalized": medicine_name.lower().strip(),

        "quantity_available": quantity_available,

        "unit": unit,

        "prescription_required": prescription_required,

        "location": supplier["location"],

        "supplier_address": supplier.get("address"),

        "status": "ACTIVE",

        "created_at": datetime.now(timezone.utc),

        "updated_at": datetime.now(timezone.utc)

    }

    result = await medical_inventory_collection.insert_one(
        document
    )

    return str(result.inserted_id)


async def search_inventory(
    query,
    latitude,
    longitude,
    radius_km=25
):

    cursor = medical_inventory_collection.find({

        "medicine_name": {
            "$regex": re.escape(query),
            "$options": "i"
        },

        "quantity_available": {
            "$gt": 0
        },

        "status": "ACTIVE"

    })

    records = await cursor.to_list(length=500)

    results = []

    for item in records:

        location = item.get("location", {})

        bank_lat = location.get("latitude")

        bank_lon = location.get("longitude")

        if bank_lat is None or bank_lon is None:
            continue

        distance = haversine_distance(

            latitude,
            longitude,

            float(bank_lat),
            float(bank_lon)

        )

        if distance > radius_km:
            continue

        results.append({

            "inventory_id": str(item["_id"]),

            "supplier_id": str(item["supplier_id"]),

            "supplier_name": item["supplier_name"],

            "medicine_name": item["medicine_name"],

            "quantity_available": item["quantity_available"],

            "unit": item["unit"],

            "prescription_required": item["prescription_required"],

            "location": location,

            "distance_km": round(distance, 2)

        })

    results.sort(
        key=lambda x: x["distance_km"]
    )

    return results


async def create_medicine_request(
    medicine_name,
    quantity,
    unit,
    delivery_location,
    prescription_reference,
    user_id
):

    document = {

        "medicine_name": medicine_name,

        "quantity": quantity,

        "unit": unit,

        "delivery_location": delivery_location,

        "prescription_reference": prescription_reference,

        "requested_by": user_id,

        "status": "REQUESTED",

        "created_at": datetime.now(timezone.utc)

    }

    result = await medical_requests_collection.insert_one(
        document
    )

    return str(result.inserted_id)
