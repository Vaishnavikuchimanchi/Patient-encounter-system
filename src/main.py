# src/main.py
from datetime import date, timedelta

from fastapi import Depends, FastAPI, Query
from sqlalchemy.orm import Session

# Database
from src.database import get_db, init_db

# Models
from src.models.appointment import Appointment
from src.schemas.appointment import AppointmentCreate, AppointmentRead
from src.schemas.doctor import DoctorCreate, DoctorRead

# Schemas
from src.schemas.patient import PatientCreate, PatientRead
from src.services.appointment_service import create_appointment
from src.services.doctor_service import create_doctor, deactivate_doctor, get_doctor

# Services
from src.services.patient_service import create_patient, get_patient

# --------------------------------------------------
# CREATE FASTAPI APP
# --------------------------------------------------
app = FastAPI(
    title="Medical Encounter Management System (MEMS)",
    version="1.0.0",
    description="Production-grade FastAPI backend for medical encounters",
    openapi_url="/openapi.json",  # ensures Swagger works
)


# --------------------------------------------------
# ROOT & HEALTH
# --------------------------------------------------
@app.get("/")
def root():
    return {"message": "MEMS FastAPI is running", "docs": "/docs", "health": "/health"}


@app.get("/health")
def health():
    return {"status": "UP"}


# --------------------------------------------------
# PATIENT APIs
# --------------------------------------------------
@app.post("/patients", response_model=PatientRead, status_code=201)
def create_patient_api(payload: PatientCreate, db: Session = Depends(get_db)):
    return create_patient(db, payload)


@app.get("/patients/{patient_id}", response_model=PatientRead)
def get_patient_api(patient_id: int, db: Session = Depends(get_db)):
    return get_patient(db, patient_id)


# --------------------------------------------------
# DOCTOR APIs
# --------------------------------------------------
@app.post("/doctors", response_model=DoctorRead, status_code=201)
def create_doctor_api(payload: DoctorCreate, db: Session = Depends(get_db)):
    return create_doctor(db, payload)


@app.get("/doctors/{doctor_id}", response_model=DoctorRead)
def get_doctor_api(doctor_id: int, db: Session = Depends(get_db)):
    return get_doctor(db, doctor_id)


@app.patch("/doctors/{doctor_id}/deactivate", response_model=DoctorRead)
def deactivate_doctor_api(doctor_id: int, db: Session = Depends(get_db)):
    return deactivate_doctor(db, doctor_id)


# --------------------------------------------------
# APPOINTMENT APIs
# --------------------------------------------------
@app.post("/appointments", response_model=AppointmentRead, status_code=201)
def create_appointment_api(payload: AppointmentCreate, db: Session = Depends(get_db)):
    return create_appointment(db, payload)


@app.get("/appointments", response_model=list[AppointmentRead])
def list_appointments_api(
    date_: date = Query(..., alias="date"),
    doctor_id: int | None = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Appointment)
    if doctor_id is not None:
        query = query.filter(Appointment.doctor_id == doctor_id)
    query = query.filter(
        Appointment.start_time >= date_,
        Appointment.start_time < date_ + timedelta(days=1),
    )
    return query.all()


# Initialize DB when starting locally
init_db()
