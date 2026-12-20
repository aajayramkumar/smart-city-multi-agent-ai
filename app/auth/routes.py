
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.auth.dependencies import (
    get_db,
    get_current_staff,
    get_current_citizen
)

from app.auth.service import (
    authenticate_staff,
    create_citizen,
    authenticate_citizen
)

from app.database.models import (
    Staff,
    User,
    Complaint,
    Department
)

from app.tools.staff_tool import (
    get_department_complaints,
    update_department_complaint_status,
    get_complaint_status_history
)

from app.tools.dashboard_tool import get_dashboard_statistics
from app.tools.tracking_tool import track_complaint
from app.tools.complaint_tool import register_complaint


logger = logging.getLogger("smart_city.auth")


# ==========================================
# ROUTERS
# ==========================================

router = APIRouter(
    prefix="/staff",
    tags=["Staff Authentication and Management"]
)

citizen_router = APIRouter(
    prefix="/citizen",
    tags=["Citizen Authentication and Management"]
)


# ==========================================
# REQUEST MODELS
# ==========================================

class ComplaintUpdateRequest(BaseModel):
    complaint_number: str = Field(
        ...,
        min_length=1,
        max_length=30
    )

    new_status: str

    remarks: str | None = Field(
        default=None,
        max_length=1000
    )


class CitizenRegisterRequest(BaseModel):
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=100
    )

    email: str = Field(
        ...,
        min_length=5,
        max_length=255
    )

    password: str = Field(
        ...,
        min_length=8,
        max_length=128
    )


class CitizenComplaintRequest(BaseModel):
    phone: str = Field(
        ...,
        pattern=r"^[0-9]{10}$"
    )

    department_name: str = Field(
        ...,
        min_length=1,
        max_length=100
    )

    title: str = Field(
        ...,
        min_length=1,
        max_length=200
    )

    description: str = Field(
        ...,
        min_length=1,
        max_length=2000
    )

    idempotency_key: str | None = Field(
        default=None,
        max_length=100
    )


# ==========================================
# STAFF LOGIN
# ==========================================

@router.post("/login")
def staff_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    result = authenticate_staff(
        db=db,
        email=form_data.username,
        password=form_data.password
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return result


# ==========================================
# STAFF PROFILE
# ==========================================

@router.get("/me")
def staff_profile(
    current_staff: Staff = Depends(get_current_staff)
):
    return {
        "success": True,
        "staff_id": current_staff.id,
        "full_name": current_staff.full_name,
        "email": current_staff.email,
        "department_id": current_staff.department_id
    }


# ==========================================
# VIEW DEPARTMENT COMPLAINTS
# ==========================================

@router.get("/complaints")
def staff_complaints(
    current_staff: Staff = Depends(get_current_staff),
    db: Session = Depends(get_db)
):
    return get_department_complaints(
        db=db,
        department_id=current_staff.department_id
    )


# ==========================================
# VIEW COMPLAINT STATUS HISTORY
# ==========================================

@router.get("/complaints/{complaint_number}/history")
def staff_complaint_history(
    complaint_number: str,
    current_staff: Staff = Depends(get_current_staff),
    db: Session = Depends(get_db)
):
    result = get_complaint_status_history(
        db=db,
        department_id=current_staff.department_id,
        complaint_number=complaint_number
    )

    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result["message"]
        )

    return result


# ==========================================
# UPDATE DEPARTMENT COMPLAINT
# ==========================================

@router.put("/complaints/status")
def staff_update_complaint(
    request: ComplaintUpdateRequest,
    current_staff: Staff = Depends(get_current_staff),
    db: Session = Depends(get_db)
):
    result = update_department_complaint_status(
        db=db,
        department_id=current_staff.department_id,
        complaint_number=request.complaint_number,
        new_status=request.new_status,
        remarks=request.remarks
    )

    if not result["success"]:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
                if result["message"].startswith("Complaint not found")
                else status.HTTP_400_BAD_REQUEST
            ),
            detail=result["message"]
        )

    return result


# ==========================================
# STAFF DASHBOARD STATISTICS
# ==========================================

@router.get("/dashboard/stats")
def staff_dashboard_statistics(
    current_staff: Staff = Depends(get_current_staff)
):
    return get_dashboard_statistics(
        department_id=current_staff.department_id
    )


# ==========================================
# CITIZEN REGISTRATION
# ==========================================

@citizen_router.post("/register")
def citizen_register(
    request: CitizenRegisterRequest,
    db: Session = Depends(get_db)
):
    result = create_citizen(
        db=db,
        full_name=request.full_name,
        email=request.email,
        password=request.password
    )

    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=result["message"]
        )

    return result


# ==========================================
# CITIZEN LOGIN
# ==========================================

@citizen_router.post("/login")
def citizen_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    result = authenticate_citizen(
        db=db,
        email=form_data.username,
        password=form_data.password
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return result


# ==========================================
# CITIZEN PROFILE
# ==========================================

@citizen_router.get("/me")
def citizen_profile(
    current_citizen: User = Depends(get_current_citizen)
):
    return {
        "success": True,
        "citizen_id": current_citizen.id,
        "full_name": current_citizen.full_name,
        "email": current_citizen.email
    }


# ==========================================
# CITIZEN - MY COMPLAINTS
# ==========================================

@citizen_router.get("/complaints")
def citizen_my_complaints(
    current_citizen: User = Depends(get_current_citizen),
    db: Session = Depends(get_db)
):
    try:
        query = (
            select(Complaint, Department.name)
            .join(
                Department,
                Complaint.department_id == Department.id
            )
            .where(
                Complaint.user_id == current_citizen.id
            )
            .order_by(Complaint.created_at.desc())
        )

        results = db.execute(query).all()

        complaints = []

        for complaint, department_name in results:
            complaints.append({
                "complaint_number": complaint.complaint_number,
                "title": complaint.title,
                "description": complaint.description,
                "department": department_name,
                "status": complaint.status,
                "created_at": complaint.created_at
            })

        return {
            "success": True,
            "total_complaints": len(complaints),
            "complaints": complaints
        }

    except Exception:
        logger.exception(
            "Failed to retrieve citizen complaints."
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve your complaints."
        )


# ==========================================
# AUTHENTICATED CITIZEN COMPLAINT REGISTRATION
# ==========================================

@citizen_router.post("/complaints")
def citizen_register_complaint(
    request: CitizenComplaintRequest,
    current_citizen: User = Depends(get_current_citizen)
):
    try:
        result = register_complaint(
            full_name=current_citizen.full_name,
            phone=request.phone,
            department_name=request.department_name,
            title=request.title,
            description=request.description,
            idempotency_key=request.idempotency_key,
            citizen_id=current_citizen.id
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    except Exception:
        logger.exception(
            "Authenticated citizen complaint registration failed."
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to register complaint."
        )


# ==========================================
# AUTHENTICATED CITIZEN COMPLAINT TRACKING
# ==========================================

@citizen_router.get("/complaints/{complaint_number}")
def citizen_track_complaint(
    complaint_number: str,
    current_citizen: User = Depends(get_current_citizen)
):
    try:
        result = track_complaint(
            complaint_number=complaint_number,
            citizen_id=current_citizen.id
        )

        if not result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Complaint not found."
            )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Citizen complaint tracking failed."
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve complaint details."
        )
