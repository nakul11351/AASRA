from datetime import datetime, timezone

from bson import ObjectId

from fastapi import HTTPException

from pymongo import ReturnDocument

from app.services.operational_collections import (
    medical_requests_collection,
    medical_inventory_collection,
    delivery_agents_collection,
    delivery_orders_collection
)

from app.services.logistics_service import (
    haversine_distance
)

from app.services.osm_service import (
    get_road_route,
    get_duration_matrix
)


def extract_location(document):

    location = document.get("location", {})

    latitude = location.get("latitude")

    longitude = location.get("longitude")

    if latitude is None or longitude is None:
        return None

    latitude = float(latitude)

    longitude = float(longitude)

    if not -90 <= latitude <= 90:
        return None

    if not -180 <= longitude <= 180:
        return None

    return latitude, longitude


async def create_delivery_order(
    request_id: str,
    inventory_id: str,
):

    if not ObjectId.is_valid(request_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid medical request ID"
        )

    if not ObjectId.is_valid(inventory_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid inventory ID"
        )

    medical_request = await medical_requests_collection.find_one({

        "_id": ObjectId(request_id),

        "status": "REQUESTED"

    })

    if not medical_request:

        raise HTTPException(
            status_code=404,
            detail="Pending medicine request not found"
        )

    inventory = await medical_inventory_collection.find_one({

        "_id": ObjectId(inventory_id),

        "status": "ACTIVE"

    })

    if not inventory:

        raise HTTPException(
            status_code=404,
            detail="Medicine inventory not found"
        )

    quantity = medical_request["quantity"]

    if inventory["quantity_available"] < quantity:

        raise HTTPException(
            status_code=409,
            detail="Insufficient medicine stock"
        )

    supplier_location = extract_location(inventory)

    destination = medical_request["delivery_location"]

    destination_location = (

        float(destination["latitude"]),

        float(destination["longitude"])

    )

    if supplier_location is None:

        raise HTTPException(
            status_code=400,
            detail="Supplier location unavailable"
        )

    # STEP 1: Calculate supplier-to-patient road route.

    try:

        delivery_route = await get_road_route(

            supplier_location[0],
            supplier_location[1],

            destination_location[0],
            destination_location[1]

        )

    except Exception as error:

        raise HTTPException(
            status_code=502,
            detail=f"OSRM delivery routing failed: {error}"
        )

    # STEP 2: Fetch available delivery agents.

    agents = await delivery_agents_collection.find({

        "status": "AVAILABLE"

    }).to_list(length=200)

    candidates = []

    for agent in agents:

        location = extract_location(agent)

        if location is None:
            continue

        distance = haversine_distance(

            location[0],
            location[1],

            supplier_location[0],
            supplier_location[1]

        )

        candidates.append({

            "agent": agent,

            "location": location,

            "distance": distance

        })

    candidates.sort(
        key=lambda x: x["distance"]
    )

    candidates = candidates[:10]

    if not candidates:

        raise HTTPException(
            status_code=404,
            detail="No available delivery agents"
        )

    # STEP 3: Calculate agent-to-supplier road ETAs.

    try:

        matrix = await get_duration_matrix(

            [
                candidate["location"]
                for candidate in candidates
            ],

            supplier_location

        )

    except Exception as error:

        raise HTTPException(
            status_code=502,
            detail=f"Delivery agent routing failed: {error}"
        )

    if not matrix:

        raise HTTPException(
            status_code=404,
            detail="No valid route to supplier found"
        )

    # STEP 4: Create order ID.

    order_id = ObjectId()

    selected_agent = None

    for route in matrix:

        index = route["ambulance_index"]

        agent = candidates[index]["agent"]

        reserved_agent = await delivery_agents_collection.find_one_and_update(

            {

                "_id": agent["_id"],

                "status": "AVAILABLE"

            },

            {

                "$set": {

                    "status": "ASSIGNED",

                    "current_order_id": order_id,

                    "assigned_at": datetime.now(timezone.utc)

                }

            },

            return_document=ReturnDocument.AFTER

        )

        if reserved_agent:

            selected_agent = reserved_agent

            agent_route = route

            break

    if selected_agent is None:

        raise HTTPException(
            status_code=409,
            detail="Delivery agents were assigned by another request"
        )

    stock_reserved = False

    try:

        # STEP 5: Atomically reserve medicine stock.

        reserved_inventory = await medical_inventory_collection.find_one_and_update(

            {

                "_id": inventory["_id"],

                "quantity_available": {
                    "$gte": quantity
                }

            },

            {

                "$inc": {
                    "quantity_available": -quantity
                },

                "$set": {
                    "updated_at": datetime.now(timezone.utc)
                }

            },

            return_document=ReturnDocument.AFTER

        )

        if not reserved_inventory:

            raise HTTPException(
                status_code=409,
                detail="Medicine stock was reserved by another request"
            )

        stock_reserved = True

        now = datetime.now(timezone.utc)

        # STEP 6: Create delivery order.

        order = {

            "_id": order_id,

            "request_id": medical_request["_id"],

            "inventory_id": inventory["_id"],

            "supplier_id": inventory["supplier_id"],

            "delivery_agent_id": selected_agent["_id"],

            "requested_by": medical_request["requested_by"],

            "medicine_name": medical_request["medicine_name"],

            "quantity": quantity,

            "unit": medical_request["unit"],

            "pickup_location": inventory["location"],

            "delivery_location": destination,

            "pickup_eta_minutes": agent_route["duration_minutes"],

            "delivery_eta_minutes": delivery_route["duration_minutes"],

            "estimated_total_minutes": round(

                agent_route["duration_minutes"]
                +
                delivery_route["duration_minutes"],

                2

            ),

            "distance_km": delivery_route["distance_km"],

            "route_geometry": delivery_route["geometry"],

            "status": "ASSIGNED",

            "routing_source": "OSRM_OPENSTREETMAP",

            "created_at": now,

            "updated_at": now

        }

        await delivery_orders_collection.insert_one(order)

        # STEP 7: Update medical request.

        await medical_requests_collection.update_one(

            {

                "_id": medical_request["_id"],

                "status": "REQUESTED"

            },

            {

                "$set": {

                    "status": "ORDERED",

                    "delivery_order_id": order_id,

                    "updated_at": now

                }

            }

        )

        return {

            "success": True,

            "order_id": str(order_id),

            "delivery_agent_id": str(selected_agent["_id"]),

            "delivery_agent_user_id": selected_agent.get("user_id"),

            "requested_by": medical_request["requested_by"],

            "medicine_name": order["medicine_name"],

            "supplier_name": inventory["supplier_name"],

            "pickup_eta_minutes": order["pickup_eta_minutes"],

            "delivery_eta_minutes": order["delivery_eta_minutes"],

            "estimated_total_minutes": order["estimated_total_minutes"],

            "distance_km": order["distance_km"],

            "route_geometry": order["route_geometry"],

            "status": "ASSIGNED"

        }

    except Exception:

        # Compensating rollback.
        # These updates are not a substitute for a MongoDB transaction.

        if stock_reserved:

            await medical_inventory_collection.update_one(

                {"_id": inventory["_id"]},

                {
                    "$inc": {
                        "quantity_available": quantity
                    }
                }

            )

        await delivery_agents_collection.update_one(

            {

                "_id": selected_agent["_id"],

                "current_order_id": order_id

            },

            {

                "$set": {
                    "status": "AVAILABLE"
                },

                "$unset": {
                    "current_order_id": "",
                    "assigned_at": ""
                }

            }

        )

        await delivery_orders_collection.delete_one({

            "_id": order_id

        })

        await medical_requests_collection.update_one(

            {
                "_id": medical_request["_id"],
                "delivery_order_id": order_id
            },

            {

                "$set": {
                    "status": "REQUESTED"
                },

                "$unset": {
                    "delivery_order_id": ""
                }

            }

        )

        raise
