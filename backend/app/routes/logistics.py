from fastapi import APIRouter, Depends, HTTPException, Query

from pydantic import BaseModel, Field

from app.core.dependencies import (
    get_current_user,
    require_roles
)

from app.services.logistics_service import (
    get_user_id,
    create_supplier,
    add_inventory,
    search_inventory,
    create_medicine_request
)


router = APIRouter(
    prefix="/logistics",
    tags=["Medical Logistics"]
)


class Coordinate(BaseModel):

    latitude: float = Field(ge=-90, le=90)

    longitude: float = Field(ge=-180, le=180)


class SupplierRequest(BaseModel):

    name: str

    address: str

    contact: str

    city: str = "Indore"

    location: Coordinate


class InventoryRequest(BaseModel):

    supplier_id: str

    medicine_name: str

    quantity_available: int = Field(ge=0)

    unit: str

    prescription_required: bool = False


class MedicineRequest(BaseModel):

    medicine_name: str

    quantity: int = Field(gt=0)

    unit: str

    delivery_location: Coordinate

    prescription_reference: str | None = None


@router.post("/suppliers")
async def register_supplier(

    request: SupplierRequest,

    user=Depends(
        require_roles("ADMIN", "DISPATCHER")
    )

):

    supplier_id = await create_supplier(

        request.name,

        request.address,

        request.contact,

        request.location.model_dump(),

        request.city

    )

    return {

        "success": True,

        "supplier_id": supplier_id,

        "message": "Supplier registered successfully"

    }


@router.post("/inventory")
async def create_inventory(

    request: InventoryRequest,

    user=Depends(
        require_roles("ADMIN", "DISPATCHER")
    )

):

    inventory_id = await add_inventory(

        request.supplier_id,

        request.medicine_name,

        request.quantity_available,

        request.unit,

        request.prescription_required

    )

    return {

        "success": True,

        "inventory_id": inventory_id

    }


@router.get("/inventory/search")
async def find_inventory(

    q: str = Query(min_length=2),

    latitude: float = Query(ge=-90, le=90),

    longitude: float = Query(ge=-180, le=180),

    radius_km: float = Query(default=25, gt=0, le=500),

    user=Depends(get_current_user)

):

    results = await search_inventory(

        q,

        latitude,

        longitude,

        radius_km

    )

    return {

        "success": True,

        "count": len(results),

        "results": results

    }


@router.post("/requests")
async def request_medicine(

    request: MedicineRequest,

    user=Depends(get_current_user)

):

    request_id = await create_medicine_request(

        request.medicine_name,

        request.quantity,

        request.unit,

        request.delivery_location.model_dump(),

        request.prescription_reference,

        get_user_id(user)

    )

    return {

        "success": True,

        "request_id": request_id,

        "status": "REQUESTED"

    }
