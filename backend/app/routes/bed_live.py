from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
import httpx

from app.core.dependencies import get_current_user

from app.services.bed_live_service import (
    get_nearest_facilities,
    search_facilities,
    get_facilities,
    get_bed_live_statistics
)


router = APIRouter(
    prefix="/bed-live",
    tags=["bed.live Integration"]
)


class NearbyRequest(BaseModel):

    latitude: float = Field(ge=-90, le=90)

    longitude: float = Field(ge=-180, le=180)

    limit: int = Field(default=10, ge=1, le=50)


@router.post("/nearest")
async def nearest_facilities(
    request: NearbyRequest,
    user=Depends(get_current_user)
):

    try:

        data = await get_nearest_facilities(
            latitude=request.latitude,
            longitude=request.longitude,
            limit=request.limit
        )

        return {
            "success": True,
            "source": "bed.live",
            "data": data
        }

    except httpx.HTTPError as exc:

        raise HTTPException(
            status_code=502,
            detail=f"bed.live API error: {str(exc)}"
        )


@router.get("/search")
async def search_medical_facilities(
    q: str = Query(min_length=2),
    country: str = Query(default=None, min_length=2, max_length=2),
    limit: int = Query(default=10, ge=1, le=50),
    user=Depends(get_current_user)
):

    try:

        data = await search_facilities(
            query=q,
            country=country,
            limit=limit
        )

        return {
            "success": True,
            "source": "bed.live",
            "data": data
        }

    except httpx.HTTPError as exc:

        raise HTTPException(
            status_code=502,
            detail=f"bed.live API error: {str(exc)}"
        )


@router.get("/facilities")
async def list_facilities(
    country: str = Query(default=None, min_length=2, max_length=2),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    user=Depends(get_current_user)
):

    try:

        data = await get_facilities(
            country=country,
            limit=limit,
            offset=offset
        )

        return {
            "success": True,
            "source": "bed.live",
            "data": data
        }

    except httpx.HTTPError as exc:

        raise HTTPException(
            status_code=502,
            detail=f"bed.live API error: {str(exc)}"
        )


@router.get("/statistics")
async def bed_live_statistics(
    user=Depends(get_current_user)
):

    try:

        data = await get_bed_live_statistics()

        return {
            "success": True,
            "source": "bed.live",
            "data": data
        }

    except httpx.HTTPError as exc:

        raise HTTPException(
            status_code=502,
            detail=f"bed.live API error: {str(exc)}"
        )
