from fastapi import APIRouter, Depends, Query, HTTPException

from bson import ObjectId
from datetime import datetime

from app.core.dependencies import require_roles

from app.services.operational_collections import (
    audit_logs_collection,
    delivery_orders_collection,
    delivery_agents_collection
)

from app.database import emergencies_collection


router = APIRouter(
    prefix="/admin",
    tags=["Admin Operations"]
)


def serialize_document(document):

    result = {}

    for key, value in document.items():

        if isinstance(value, ObjectId):

            result[key] = str(value)

        elif isinstance(value, datetime):

            result[key] = value.isoformat()

        else:

            result[key] = value

    return result


@router.get("/audit-logs")
async def get_audit_logs(

    limit: int = Query(default=50, ge=1, le=200),

    user=Depends(require_roles("ADMIN"))

):

    cursor = audit_logs_collection.find().sort(
        "created_at",
        -1
    ).limit(limit)

    records = await cursor.to_list(length=limit)

    return {
        "count": len(records),
        "records": [
            serialize_document(record)
            for record in records
        ]
    }


@router.get("/emergency-history")
async def emergency_history(

    limit: int = Query(default=50, ge=1, le=200),

    user=Depends(require_roles("ADMIN"))

):

    cursor = emergencies_collection.find().sort(
        "created_at",
        -1
    ).limit(limit)

    records = await cursor.to_list(length=limit)

    return {
        "count": len(records),
        "records": [
            serialize_document(record)
            for record in records
        ]
    }


@router.get("/delivery-history")
async def delivery_history(

    limit: int = Query(default=50, ge=1, le=200),

    user=Depends(require_roles("ADMIN"))

):

    cursor = delivery_orders_collection.find().sort(
        "created_at",
        -1
    ).limit(limit)

    records = await cursor.to_list(length=limit)

    return {
        "count": len(records),
        "records": [
            serialize_document(record)
            for record in records
        ]
    }


@router.get("/delivery-agents")
async def delivery_agents(

    user=Depends(require_roles("ADMIN"))

):

    agents = await delivery_agents_collection.find().to_list(
        length=200
    )

    return {
        "count": len(agents),
        "agents": [
            serialize_document(agent)
            for agent in agents
        ]
    }
