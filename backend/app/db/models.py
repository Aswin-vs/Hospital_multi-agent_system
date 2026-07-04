from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from pydantic import EmailStr
import sqlalchemy as sa
from sqlalchemy.types import JSON

class PatientBase(SQLModel):
    name: str = Field(index=True)
    phone: str = Field(index=True)
    email: Optional[EmailStr] = None
    dob: date
    language_pref: str = Field(default="en")  # en or hi

class Patient(PatientBase, table=True):
    __tablename__ = "patients"
    id: Optional[int] = Field(default=None, primary_key=True)
    
    appointments: List["Appointment"] = Relationship(back_populates="patient")
    invoices: List["Invoice"] = Relationship(back_populates="patient")
    refill_requests: List["RefillRequest"] = Relationship(back_populates="patient")
    insurance_claims: List["InsuranceClaim"] = Relationship(back_populates="patient")
    escalation_tickets: List["EscalationTicket"] = Relationship(back_populates="patient")


class DoctorBase(SQLModel):
    name: str = Field(index=True)
    specialty: str = Field(index=True)
    department: str
    consultation_fee: float

class Doctor(DoctorBase, table=True):
    __tablename__ = "doctors"
    id: Optional[int] = Field(default=None, primary_key=True)
    
    appointments: List["Appointment"] = Relationship(back_populates="doctor")


class AppointmentBase(SQLModel):
    patient_id: int = Field(foreign_key="patients.id")
    doctor_id: int = Field(foreign_key="doctors.id")
    slot_datetime: datetime = Field(index=True)
    status: str = Field(default="booked")  # booked/cancelled/completed/no_show
    no_show_risk_score: Optional[float] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Appointment(AppointmentBase, table=True):
    __tablename__ = "appointments"
    id: Optional[int] = Field(default=None, primary_key=True)
    
    patient: Patient = Relationship(back_populates="appointments")
    doctor: Doctor = Relationship(back_populates="appointments")
    invoices: List["Invoice"] = Relationship(back_populates="appointment")


class InvoiceBase(SQLModel):
    appointment_id: Optional[int] = Field(default=None, foreign_key="appointments.id")
    patient_id: int = Field(foreign_key="patients.id")
    amount: float
    status: str = Field(default="pending")  # paid/pending/refunded
    line_items: Any = Field(default={}, sa_column=sa.Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

class Invoice(InvoiceBase, table=True):
    __tablename__ = "invoices"
    id: Optional[int] = Field(default=None, primary_key=True)
    
    patient: Patient = Relationship(back_populates="invoices")
    appointment: Optional[Appointment] = Relationship(back_populates="invoices")
    payments: List["Payment"] = Relationship(back_populates="invoice")


class MedicineBase(SQLModel):
    name: str = Field(index=True)
    generic_name: str
    stock_qty: int = Field(default=0)
    unit_price: float
    category: str
    requires_rx: bool = Field(default=False)

class Medicine(MedicineBase, table=True):
    __tablename__ = "medicines"
    id: Optional[int] = Field(default=None, primary_key=True)
    
    refill_requests: List["RefillRequest"] = Relationship(back_populates="medicine")


class RefillRequestBase(SQLModel):
    patient_id: int = Field(foreign_key="patients.id")
    medicine_id: int = Field(foreign_key="medicines.id")
    prescription_ref: Optional[str] = None
    status: str = Field(default="pending")  # pending/approved/dispensed/rejected
    created_at: datetime = Field(default_factory=datetime.utcnow)

class RefillRequest(RefillRequestBase, table=True):
    __tablename__ = "refill_requests"
    id: Optional[int] = Field(default=None, primary_key=True)
    
    patient: Patient = Relationship(back_populates="refill_requests")
    medicine: Medicine = Relationship(back_populates="refill_requests")


class PaymentBase(SQLModel):
    invoice_id: int = Field(foreign_key="invoices.id")
    amount: float
    method: str  # upi/card/cash
    transaction_ref: Optional[str] = None
    paid_at: datetime = Field(default_factory=datetime.utcnow)

class Payment(PaymentBase, table=True):
    __tablename__ = "payments"
    id: Optional[int] = Field(default=None, primary_key=True)
    
    invoice: Invoice = Relationship(back_populates="payments")


class InsuranceClaimBase(SQLModel):
    patient_id: int = Field(foreign_key="patients.id")
    insurer: str
    policy_number: str
    status: str = Field(default="pending")
    coverage_pct: float
    created_at: datetime = Field(default_factory=datetime.utcnow)

class InsuranceClaim(InsuranceClaimBase, table=True):
    __tablename__ = "insurance_claims"
    id: Optional[int] = Field(default=None, primary_key=True)
    
    patient: Patient = Relationship(back_populates="insurance_claims")


class EscalationTicketBase(SQLModel):
    patient_id: Optional[int] = Field(default=None, foreign_key="patients.id")
    reason: str
    conversation_context: Any = Field(default={}, sa_column=sa.Column(JSON))
    status: str = Field(default="open")  # open/resolved
    created_at: datetime = Field(default_factory=datetime.utcnow)

class EscalationTicket(EscalationTicketBase, table=True):
    __tablename__ = "escalation_tickets"
    id: Optional[int] = Field(default=None, primary_key=True)
    
    patient: Optional[Patient] = Relationship(back_populates="escalation_tickets")


class AuditLogBase(SQLModel):
    actor: str  # agent name
    action: str
    payload: Any = Field(default={}, sa_column=sa.Column(JSON))
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class AuditLog(AuditLogBase, table=True):
    __tablename__ = "audit_log"
    id: Optional[int] = Field(default=None, primary_key=True)
