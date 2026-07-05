import os
import sys
from datetime import datetime, date, timedelta
import random

# Add backend to path so we can import app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sqlmodel import Session, SQLModel, create_engine
from app.db.models import Patient, Doctor, Appointment, Invoice, Medicine, RefillRequest
from app.config import settings

def generate_realistic_data():
    engine = create_engine(settings.database_url)
    
    # Drop and recreate all tables for a clean slate
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)
    
    with Session(engine) as session:
        # 1. Generate Patients
        print("Generating Patients...")
        patient_names = ["John Doe", "Jane Smith", "Robert Johnson", "Emily Davis", "Michael Brown", "Sarah Wilson", "David Miller", "Lisa Moore", "James Taylor", "Emma Anderson"]
        patients = []
        for i, name in enumerate(patient_names):
            p = Patient(
                name=name,
                phone=f"555-010{i}",
                email=f"{name.split()[0].lower()}@example.com",
                dob=date(1970 + random.randint(0, 30), random.randint(1, 12), random.randint(1, 28))
            )
            session.add(p)
            patients.append(p)
        session.commit()
        for p in patients: session.refresh(p)

        # 2. Generate Doctors (50+ Doctors across 10 Departments)
        print("Generating Doctors...")
        departments = {
            "Cardiology": ["Cardiologist", "Interventional Cardiologist", "Electrophysiologist"],
            "Neurology": ["Neurologist", "Neurosurgeon"],
            "Oncology": ["Medical Oncologist", "Radiation Oncologist", "Surgical Oncologist"],
            "Pediatrics": ["General Pediatrician", "Pediatric Surgeon"],
            "Orthopedics": ["Orthopedic Surgeon", "Sports Medicine Specialist"],
            "Dermatology": ["General Dermatologist", "Cosmetic Dermatologist"],
            "Psychiatry": ["General Psychiatrist", "Addiction Psychiatrist"],
            "Emergency": ["ER Physician", "Trauma Surgeon"],
            "Internal Medicine": ["Primary Care Physician", "Endocrinologist", "Gastroenterologist", "Pulmonologist"],
            "Surgery": ["General Surgeon", "Plastic Surgeon"]
        }
        
        doctor_last_names = ["Evans", "Harris", "Clark", "Lewis", "Robinson", "Walker", "Perez", "Hall", "Young", "Allen", "Sanchez", "Wright", "King", "Scott", "Green", "Baker", "Adams", "Nelson", "Hill", "Ramirez"]
        doctors = []
        for dept, specialties in departments.items():
            for _ in range(5): # 5 doctors per department = 50 doctors
                doc = Doctor(
                    name=f"Dr. {random.choice(['James', 'Mary', 'John', 'Patricia', 'Robert', 'Jennifer', 'Michael', 'Linda'])} {random.choice(doctor_last_names)}",
                    specialty=random.choice(specialties),
                    department=dept,
                    consultation_fee=round(random.uniform(150.0, 500.0), 2)
                )
                session.add(doc)
                doctors.append(doc)
        session.commit()
        for d in doctors: session.refresh(d)

        # 3. Generate Appointments (Past, Present, Future)
        print("Generating Appointments...")
        appointments = []
        now = datetime.now()
        for _ in range(100):
            p = random.choice(patients)
            d = random.choice(doctors)
            # -30 days to +30 days
            days_offset = random.randint(-30, 30)
            slot_time = now.replace(hour=random.randint(9, 16), minute=0, second=0, microsecond=0) + timedelta(days=days_offset)
            
            if days_offset < 0:
                status = random.choice(["completed", "completed", "completed", "no_show", "cancelled"])
            else:
                status = "booked"
                
            appt = Appointment(
                patient_id=p.id,
                doctor_id=d.id,
                slot_datetime=slot_time,
                status=status,
                no_show_risk_score=random.uniform(0.01, 0.99)
            )
            session.add(appt)
            appointments.append(appt)
        session.commit()
        for a in appointments: session.refresh(a)
        
        # 4. Generate Invoices
        print("Generating Invoices...")
        for appt in appointments:
            if appt.status == "completed":
                # Create invoice
                inv = Invoice(
                    patient_id=appt.patient_id,
                    appointment_id=appt.id,
                    amount=appt.doctor.consultation_fee,
                    status=random.choice(["paid", "paid", "pending"]),
                    line_items={"Consultation": appt.doctor.consultation_fee}
                )
                session.add(inv)
                
            elif appt.status == "booked" and random.random() < 0.2:
                # 20% of upcoming appointments have pending invoices
                inv = Invoice(
                    patient_id=appt.patient_id,
                    appointment_id=appt.id,
                    amount=appt.doctor.consultation_fee,
                    status="pending",
                    line_items={"Consultation Pre-payment": appt.doctor.consultation_fee}
                )
                session.add(inv)
                
        # 5. Generate Medicines
        print("Generating Pharmacy Inventory...")
        meds_data = [
            ("Amoxicillin", "Amoxicillin Trihydrate", 500, 15.50, "Antibiotics", True),
            ("Lisinopril", "Lisinopril", 300, 25.00, "Cardiovascular", True),
            ("Levothyroxine", "Levothyroxine Sodium", 800, 12.00, "Hormones", True),
            ("Atorvastatin", "Atorvastatin Calcium", 650, 45.00, "Cardiovascular", True),
            ("Metformin", "Metformin Hydrochloride", 1200, 10.00, "Antidiabetic", True),
            ("Amlodipine", "Amlodipine Besylate", 400, 18.00, "Cardiovascular", True),
            ("Metoprolol", "Metoprolol Tartrate", 550, 22.00, "Cardiovascular", True),
            ("Albuterol", "Albuterol Sulfate", 150, 35.00, "Respiratory", True),
            ("Omeprazole", "Omeprazole", 900, 28.00, "Gastrointestinal", False),
            ("Losartan", "Losartan Potassium", 450, 30.00, "Cardiovascular", True),
            ("Gabapentin", "Gabapentin", 200, 40.00, "Neurological", True),
            ("Hydrochlorothiazide", "Hydrochlorothiazide", 700, 15.00, "Diuretic", True),
            ("Sertraline", "Sertraline Hydrochloride", 350, 50.00, "Antidepressant", True),
            ("Montelukast", "Montelukast Sodium", 250, 42.00, "Respiratory", True),
            ("Fluticasone", "Fluticasone Propionate", 180, 55.00, "Respiratory", True),
            ("Paracetamol", "Acetaminophen", 5000, 5.00, "Analgesic", False),
            ("Ibuprofen", "Ibuprofen", 3000, 8.00, "Analgesic", False),
            ("Loratadine", "Loratadine", 1500, 12.00, "Antihistamine", False),
            ("Cetirizine", "Cetirizine Hydrochloride", 1200, 14.00, "Antihistamine", False),
            ("Diphenhydramine", "Diphenhydramine", 800, 9.00, "Antihistamine", False)
        ]
        
        for m in meds_data:
            session.add(Medicine(
                name=m[0], generic_name=m[1], stock_qty=m[2], unit_price=m[3], category=m[4], requires_rx=m[5]
            ))
            
        session.commit()
        print("✅ Database successfully populated with realistic massive data!")

if __name__ == "__main__":
    generate_realistic_data()
