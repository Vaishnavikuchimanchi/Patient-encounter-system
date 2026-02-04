# src/schemas/__init__.py

from .appointment import Appointment as Appointment
from .doctor import Doctor as Doctor
from .patient import Patient as Patient

__all__ = ["Appointment", "Doctor", "Patient"]
