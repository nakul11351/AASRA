from fastapi import APIRouter, Depends, HTTPException, Query

from bson import ObjectId

from app.core.dependencies import get_current_user

from app.services.logistics_service import get_user_id

from app.services.operational_collections import (
    notifications_collection
)


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


@router.get("/mine")
async def get_my_notifications(

    limit: int = Query(default=30, ge=1, le=100),

    user=Depends(get_current_user)

):

    user_id = get_user_id(user)

    cursor = notifications_collection.find({

        "user_id": user_id

    }).sort(

        "created_at",

        -1

    ).limit(limit)

    notifications = await cursor.to_list(
        length=limit
    )

    return {

        "count": len(notifications),

        "notifications": [

            {

                "id": str(item["_id"]),

                "type": item["type"],

                "title": item["title"],

                "message": item["message"],

                "data": item["data"],

                "is_read": item["is_read"],

                "created_at": item["created_at"]

            }

            for item in notifications

        ]

    }


@router.patch("/{notification_id}/read")
async def mark_notification_read(

    notification_id: str,

    user=Depends(get_current_user)

):

    if not ObjectId.is_valid(notification_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid notification ID"
        )

    result = await notifications_collection.update_one(

        {

            "_id": ObjectId(notification_id),

            "user_id": get_user_id(user)

        },

        {

            "$set": {
                "is_read": True
            }

        }

    )

    if result.matched_count == 0:

        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    return {

        "success": True,

        "message": "Notification marked as read"

    }
