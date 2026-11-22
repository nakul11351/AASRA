from fastapi import APIRouter

router = APIRouter(
    prefix="/health",
    tags=["System Health"]
)


@router.get("/live")
async def application_health():

    return {
        "success": True,
        "application": "AASRA",
        "status": "RUNNING"
    }
