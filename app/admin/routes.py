from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from app.auth.dependencies import get_db
from app.auth.security import hash_password
from app.database.models import Admin, Department, Staff, Complaint
from app.admin.dependencies import get_current_admin
from app.admin.service import authenticate_admin
from app.tools.dashboard_tool import get_dashboard_statistics


router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


# ==========================================
# REQUEST SCHEMAS
# ==========================================

class StaffCreate(BaseModel):
    full_name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    department_id: int = Field(gt=0)


class StaffUpdate(BaseModel):
    full_name: str | None = Field(default=None, max_length=100)
    email: str | None = Field(default=None, max_length=255)
    department_id: int | None = Field(default=None, gt=0)


class StaffStatusUpdate(BaseModel):
    is_active: bool


class DepartmentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=5000)


class DepartmentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=5000)


class DepartmentStatusUpdate(BaseModel):
    is_active: bool


# ==========================================
# HELPERS
# ==========================================

def validate_email(email: str):
    email = email.strip().lower()

    if "@" not in email:
        raise HTTPException(
            status_code=400,
            detail="Invalid email address."
        )

    local, domain = email.split("@", 1)

    if not local or "." not in domain or domain.startswith(".") or domain.endswith("."):
        raise HTTPException(
            status_code=400,
            detail="Invalid email address."
        )

    return email


def check_department(db: Session, department_id: int):
    department = db.get(Department, department_id)

    if department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found."
        )

    if not department.is_active:
        raise HTTPException(
            status_code=400,
            detail="Cannot assign staff to an inactive department."
        )

    return department


def staff_response(staff: Staff):
    return {
        "id": staff.id,
        "full_name": staff.full_name,
        "email": staff.email,
        "department_id": staff.department_id,
        "is_active": staff.is_active
    }


def department_response(department: Department):
    return {
        "id": department.id,
        "name": department.name,
        "description": department.description,
        "is_active": department.is_active
    }


def validate_department_name(name: str):
    name = name.strip()

    if not name:
        raise HTTPException(
            status_code=400,
            detail="Department name cannot be empty."
        )

    return name


# ==========================================
# ADMIN LOGIN
# ==========================================

@router.post("/login")
def admin_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    result = authenticate_admin(
        db,
        form_data.username,
        form_data.password
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin email or password."
        )

    return result


# ==========================================
# ADMIN PROFILE
# ==========================================

@router.get("/me")
def admin_profile(
    current_admin: Admin = Depends(get_current_admin)
):
    return {
        "success": True,
        "id": current_admin.id,
        "full_name": current_admin.full_name,
        "email": current_admin.email
    }


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@router.get("/dashboard/stats")
def admin_dashboard_statistics(
    current_admin: Admin = Depends(get_current_admin)
):
    return get_dashboard_statistics()


# ==========================================
# DEPARTMENT MANAGEMENT
# ==========================================

@router.get("/departments")
def get_all_departments(
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    departments = db.scalars(
        select(Department).order_by(Department.id)
    ).all()

    return {
        "success": True,
        "departments": [
            department_response(department)
            for department in departments
        ]
    }


@router.post("/departments", status_code=status.HTTP_201_CREATED)
def create_department(
    data: DepartmentCreate,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    name = validate_department_name(data.name)

    existing_department = db.scalar(
        select(Department).where(
            func.lower(Department.name) == name.lower()
        )
    )

    if existing_department:
        raise HTTPException(
            status_code=409,
            detail="A department with this name already exists."
        )

    department = Department(
        name=name,
        description=data.description.strip() if data.description else None,
        is_active=True
    )

    try:
        db.add(department)
        db.commit()
        db.refresh(department)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not create department. The department name may already exist."
        )

    return {
        "success": True,
        "message": "Department created successfully.",
        "department": department_response(department)
    }


@router.put("/departments/{department_id}")
def update_department(
    department_id: int,
    data: DepartmentUpdate,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    department = db.get(Department, department_id)

    if department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found."
        )

    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No update information provided."
        )

    if "name" in updates:
        if updates["name"] is None:
            raise HTTPException(
                status_code=400,
                detail="Department name cannot be null."
            )

        name = validate_department_name(updates["name"])
        existing_department = db.scalar(
            select(Department).where(
                func.lower(Department.name) == name.lower(),
                Department.id != department_id
            )
        )

        if existing_department:
            raise HTTPException(
                status_code=409,
                detail="A department with this name already exists."
            )

        department.name = name

    if "description" in updates:
        department.description = (
            updates["description"].strip()
            if updates["description"] is not None
            else None
        )

    try:
        db.commit()
        db.refresh(department)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not update department details."
        )

    return {
        "success": True,
        "message": "Department details updated successfully.",
        "department": department_response(department)
    }


@router.patch("/departments/{department_id}/status")
def update_department_status(
    department_id: int,
    data: DepartmentStatusUpdate,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    department = db.get(Department, department_id)

    if department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found."
        )

    # Do not deactivate a department while active staff are assigned to it.
    if not data.is_active:
        active_staff_count = db.scalar(
            select(func.count(Staff.id)).where(
                Staff.department_id == department_id,
                Staff.is_active.is_(True)
            )
        ) or 0

        if active_staff_count > 0:
            raise HTTPException(
                status_code=409,
                detail=(
                    "Cannot deactivate this department while active staff are assigned. "
                    "Reassign or deactivate those staff members first."
                )
            )

    department.is_active = data.is_active
    db.commit()
    db.refresh(department)

    return {
        "success": True,
        "message": "Department status updated successfully.",
        "department": department_response(department)
    }


# ==========================================
# VIEW ALL STAFF
# ==========================================

@router.get("/staff")
def get_all_staff(
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    staff_members = db.scalars(
        select(Staff).order_by(Staff.id)
    ).all()

    return {
        "success": True,
        "staff": [
            staff_response(staff)
            for staff in staff_members
        ]
    }


# ==========================================
# ADD STAFF
# ==========================================

@router.post("/staff", status_code=201)
def create_staff(
    data: StaffCreate,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    full_name = data.full_name.strip()
    email = validate_email(data.email)

    if not full_name:
        raise HTTPException(
            status_code=400,
            detail="Staff name cannot be empty."
        )

    existing_staff = db.scalar(
        select(Staff).where(
            func.lower(Staff.email) == email
        )
    )

    if existing_staff:
        raise HTTPException(
            status_code=409,
            detail="Email already exists."
        )

    check_department(db, data.department_id)

    staff = Staff(
        full_name=full_name,
        email=email,
        password_hash=hash_password(data.password),
        department_id=data.department_id,
        is_active=True
    )

    try:
        db.add(staff)
        db.commit()
        db.refresh(staff)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Staff email already exists."
        )

    return {
        "success": True,
        "message": "Staff member created successfully.",
        "staff": staff_response(staff)
    }


# ==========================================
# EDIT STAFF
# ==========================================

@router.put("/staff/{staff_id}")
def update_staff(
    staff_id: int,
    data: StaffUpdate,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    staff = db.get(Staff, staff_id)

    if staff is None:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found."
        )

    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No update information provided."
        )

    for field, value in updates.items():
        if value is None:
            raise HTTPException(
                status_code=400,
                detail=f"{field} cannot be null."
            )

    if "full_name" in updates:
        name = updates["full_name"].strip()

        if not name:
            raise HTTPException(
                status_code=400,
                detail="Staff name cannot be empty."
            )

        staff.full_name = name

    if "email" in updates:
        email = validate_email(updates["email"])

        existing_staff = db.scalar(
            select(Staff).where(
                func.lower(Staff.email) == email,
                Staff.id != staff_id
            )
        )

        if existing_staff:
            raise HTTPException(
                status_code=409,
                detail="Email already exists."
            )

        staff.email = email

    if "department_id" in updates:
        check_department(db, updates["department_id"])
        staff.department_id = updates["department_id"]

    try:
        db.commit()
        db.refresh(staff)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not update staff details."
        )

    return {
        "success": True,
        "message": "Staff details updated successfully.",
        "staff": staff_response(staff)
    }


# ==========================================
# ACTIVATE / DEACTIVATE STAFF
# ==========================================

@router.patch("/staff/{staff_id}/status")
def update_staff_status(
    staff_id: int,
    data: StaffStatusUpdate,
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    staff = db.get(Staff, staff_id)

    if staff is None:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found."
        )

    staff.is_active = data.is_active
    db.commit()
    db.refresh(staff)

    return {
        "success": True,
        "message": "Staff status updated successfully.",
        "staff": staff_response(staff)
    }


# ==========================================
# CITY-WIDE COMPLAINTS
# ==========================================

@router.get("/complaints")
def get_all_complaints(
    db: Session = Depends(get_db),
    current_admin: Admin = Depends(get_current_admin)
):
    results = db.execute(
        select(
            Complaint,
            Department.name
        )
        .join(
            Department,
            Complaint.department_id == Department.id
        )
        .order_by(Complaint.created_at.desc())
        .limit(200)
    ).all()

    return {
        "success": True,
        "total_returned": len(results),
        "complaints": [
            {
                "id": complaint.id,
                "complaint_number": complaint.complaint_number,
                "description": complaint.description,
                "status": complaint.status,
                "department": department_name,
                "created_at": (
                    complaint.created_at.isoformat()
                    if complaint.created_at
                    else None
                )
            }
            for complaint, department_name in results
        ]
    }
