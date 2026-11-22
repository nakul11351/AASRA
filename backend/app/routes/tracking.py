import os

from pathlib import Path

from dotenv import load_dotenv

import jwt

from bson import ObjectId

from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect,
    Query
)

from app.services.operational_collections import (
    users_collection,
    emergencies_collection,
    ambulances_collection,
    delivery_agents_collection
)

from app.services.connection_manager import manager

from app.services.tracking_service import save_location


load_dotenv(
    Path(__file__).resolve().parents[2] / ".env"
)


router = APIRouter(
    tags=["Live GPS Tracking"]
)


async def authenticate_websocket(token: str):

    secret = os.getenv("JWT_SECRET")

    algorithm = os.getenv(
        "JWT_ALGORITHM",
        "HS256"
    )

    if not secret:

        raise ValueError("JWT_SECRET is not configured")

    claims = jwt.decode(
        token,
        secret,
        algorithms=[algorithm]
    )

    subject = claims.get("sub")

    if not subject:

        raise ValueError("Invalid token subject")

    user = None

    if ObjectId.is_valid(subject):

        user = await users_collection.find_one({

            "_id": ObjectId(subject)

        })

    if user is None:

        user = await users_collection.find_one({

            "email": subject

        })

    if user is None:

        raise ValueError("Authenticated user not found")

    roles = user.get("roles") or [
        user.get("role", "")
    ]

    if isinstance(roles, str):

        roles = [roles]

    return {

        "user_id": str(user["_id"]),

        "roles": [
            str(role).upper()
            for role in roles
        ]

    }


async def authorize_tracking(
    entity_type,
    entity_id,
    user_id,
    roles
):

    if entity_type == "ambulance":

        collection = ambulances_collection

    elif entity_type == "delivery_agent":

        collection = delivery_agents_collection

    else:

        return False

    if not ObjectId.is_valid(entity_id):

        return False

    entity = await collection.find_one({

        "_id": ObjectId(entity_id)

    })

    if not entity:

        return False

    if set(roles).intersection({

        "ADMIN",
        "DISPATCHER"

    }):

        return True

    owners = [

        entity.get("user_id"),

        entity.get("driver_id"),

        entity.get("assigned_driver_id")

    ]

    if any(
        str(owner) == user_id
        for owner in owners
        if owner is not None
    ):

        return True

    # Also allow a patient associated with the current emergency
    # to subscribe to the assigned ambulance.

    if entity_type == "ambulance":

        emergency_id = entity.get("current_emergency_id")

        if emergency_id:

            emergency = await emergencies_collection.find_one({

                "_id": emergency_id

            })

            if emergency:

                patient_owners = [

                    emergency.get("user_id"),

                    emergency.get("created_by"),

                    emergency.get("patient_user_id")

                ]

                if any(
                    str(owner) == user_id
                    for owner in patient_owners
                    if owner is not None
                ):

                    return True

    return False


@router.websocket(
    "/ws/tracking/{entity_type}/{entity_id}"
)
async def tracking_socket(

    websocket: WebSocket,

    entity_type: str,

    entity_id: str,

    token: str = Query(),

    mode: str = Query(default="subscribe")

):

    if mode not in {"publish", "subscribe"}:

        await websocket.close(code=1008)

        return

    try:

        user = await authenticate_websocket(token)

    except Exception:

        await websocket.close(code=4401)

        return

    authorized = await authorize_tracking(

        entity_type,

        entity_id,

        user["user_id"],

        user["roles"]

    )

    if not authorized:

        await websocket.close(code=4403)

        return

    channel = f"{entity_type}:{entity_id}"

    await manager.connect(
        channel,
        websocket
    )

    try:

        await websocket.send_json({

            "type": "CONNECTED",

            "entity_id": entity_id,

            "mode": mode

        })

        if mode == "publish":

            while True:

                data = await websocket.receive_json()

                latitude = data.get("latitude")

                longitude = data.get("longitude")

                if not isinstance(latitude, (int, float)):

                    await websocket.send_json({

                        "error": "Invalid latitude"

                    })

                    continue

                if not isinstance(longitude, (int, float)):

                    await websocket.send_json({

                        "error": "Invalid longitude"

                    })

                    continue

                if not -90 <= latitude <= 90:

                    await websocket.send_json({

                        "error": "Latitude out of range"

                    })

                    continue

                if not -180 <= longitude <= 180:

                    await websocket.send_json({

                        "error": "Longitude out of range"

                    })

                    continue

                location_data = await save_location(

                    entity_type,

                    entity_id,

                    latitude,

                    longitude,

                    user["user_id"]

                )

                await manager.broadcast(

                    channel,

                    {

                        "type": "LOCATION_UPDATE",

                        "data": location_data

                    }

                )

        else:

            while True:

                message = await websocket.receive_text()

                if message == "ping":

                    await websocket.send_json({

                        "type": "PONG"

                    })

    except WebSocketDisconnect:

        pass

    except Exception:

        try:

            await websocket.close(code=1011)

        except Exception:

            pass

    finally:

        manager.disconnect(
            channel,
            websocket
        )
