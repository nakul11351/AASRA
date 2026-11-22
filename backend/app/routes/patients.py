from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId

from app.models.patient import Patient
from app.database import patients_collection
from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/patients",
    tags=["Patients"]
)


@router.post("/")
async def register_patient(
    patient: Patient,
    user=Depends(get_current_user)
):

    data = patient.model_dump()

    data["user_id"] = user["user_id"]

    result = await patients_collection.insert_one(data)

    return {
        "message": "Patient registered",
        "patient_id": str(result.inserted_id)
    }


@router.get("/")
async def get_patients(
    user=Depends(get_current_user)
):

    patients = []

    async for patient in patients_collection.find():

        patient["_id"] = str(patient["_id"])
        patients.append(patient)

    return patients


@router.get("/{patient_id}")
async def get_patient(
    patient_id: str,
    user=Depends(get_current_user)
):

    if not ObjectId.is_valid(patient_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid patient ID"
        )

    patient = await patients_collection.find_one(
        {"_id": ObjectId(patient_id)}
    )

    if not patient:

        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    patient["_id"] = str(patient["_id"])

    return patient
