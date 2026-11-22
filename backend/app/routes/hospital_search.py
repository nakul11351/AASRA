from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.dependencies import get_current_user
from app.services.hospital_service import recommend_hospitals


router = APIRouter(
    prefix="/hospital-search",
    tags=["Hospital Recommendation"]
)


class HospitalSearchRequest(BaseModel):

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    require_icu: bool = False


@router.post("/nearby")
async def nearby_hospitals(
    request: HospitalSearchRequest,
    user=Depends(get_current_user)
):

    hospitals = await recommend_hospitals(
        latitude=request.latitude,
        longitude=request.longitude,
        require_icu=request.require_icu
    )

    return {
        "success": True,
        "total_hospitals": len(hospitals),
        "hospitals": hospitals
    }
