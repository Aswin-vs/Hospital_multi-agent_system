import asyncio
import random
from datetime import datetime, timedelta
from faker import Faker
import sys
import os

# Add backend directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import engine, init_db
from app.db.models import (
    Patient, Doctor, Appointment, Invoice, Medicine, 
    RefillRequest, Payment, InsuranceClaim
)

fake = Faker()

async def seed_data():
    await init_db()
    
    async with AsyncSession(engine, expire_on_commit=False) as session:
        # Seed Doctors
        specialties = ["Cardiology", "Neurology", "Orthopedics", "Pediatrics", "General Medicine", "Dermatology"]
        doctors = []
        for _ in range(15):
            doc = Doctor(
                name=f"Dr. {fake.first_name()} {fake.last_name()}",
                specialty=random.choice(specialties),
                department=f"{fake.word().capitalize()} Department",
                consultation_fee=round(random.uniform(500, 2500), 2)
            )
            session.add(doc)
            doctors.append(doc)
        
        # Seed Patients
        patients = []
        for _ in range(50):
            patient = Patient(
                name=fake.name(),
                phone=fake.phone_number()[:15],
                email=fake.email(),
                dob=fake.date_of_birth(minimum_age=5, maximum_age=90),
                language_pref=random.choice(["en", "hi"])
            )
            session.add(patient)
            patients.append(patient)
            
        await session.commit()
        
        # Reload doctors and patients to get IDs
        for doc in doctors:
            await session.refresh(doc)
        for patient in patients:
            await session.refresh(patient)

        # Seed Medicines
        categories = ["Antibiotic", "Painkiller", "Vitamin", "Antihistamine", "Cardiovascular"]
        medicines = []
        for _ in range(25):
            med = Medicine(
                name=fake.word().capitalize() + "mol",
                generic_name=fake.word().lower(),
                stock_qty=random.randint(0, 500),
                unit_price=round(random.uniform(10, 500), 2),
                category=random.choice(categories),
                requires_rx=random.choice([True, False])
            )
            session.add(med)
            medicines.append(med)
        
        await session.commit()
        for med in medicines:
            await session.refresh(med)

        # Seed Appointments, Invoices, Payments
        statuses = ["booked", "completed", "cancelled", "no_show"]
        for _ in range(100):
            patient = random.choice(patients)
            doctor = random.choice(doctors)
            
            # Random date between -30 days and +30 days
            delta = timedelta(days=random.randint(-30, 30))
            slot_datetime = datetime.now() + delta
            
            appt = Appointment(
                patient_id=patient.id,
                doctor_id=doctor.id,
                slot_datetime=slot_datetime,
                status=random.choice(statuses),
                no_show_risk_score=random.uniform(0.1, 0.9) if slot_datetime > datetime.now() else None
            )
            session.add(appt)
            await session.commit()
            await session.refresh(appt)
            
            if appt.status == "completed":
                invoice = Invoice(
                    appointment_id=appt.id,
                    patient_id=patient.id,
                    amount=doctor.consultation_fee,
                    status=random.choice(["paid", "pending"]),
                    line_items={"Consultation": doctor.consultation_fee}
                )
                session.add(invoice)
                await session.commit()
                await session.refresh(invoice)
                
                if invoice.status == "paid":
                    payment = Payment(
                        invoice_id=invoice.id,
                        amount=invoice.amount,
                        method=random.choice(["upi", "card", "cash"]),
                        transaction_ref=fake.uuid4()
                    )
                    session.add(payment)
                    await session.commit()

        # Seed Insurance Claims
        for _ in range(20):
            patient = random.choice(patients)
            claim = InsuranceClaim(
                patient_id=patient.id,
                insurer=fake.company(),
                policy_number=fake.bothify(text='POL-####-????'),
                status=random.choice(["pending", "approved", "rejected"]),
                coverage_pct=random.choice([50.0, 80.0, 100.0])
            )
            session.add(claim)
            
        # Seed Refill Requests
        for _ in range(30):
            patient = random.choice(patients)
            med = random.choice(medicines)
            req = RefillRequest(
                patient_id=patient.id,
                medicine_id=med.id,
                prescription_ref=fake.uuid4() if med.requires_rx else None,
                status=random.choice(["pending", "approved", "dispensed", "rejected"])
            )
            session.add(req)
            
        await session.commit()
        print("Database seeded successfully!")

if __name__ == "__main__":
    asyncio.run(seed_data())
