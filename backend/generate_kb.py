import os

KNOWLEDGE_BASE_DIR = os.path.join(os.path.dirname(__file__), "knowledge_base")
os.makedirs(KNOWLEDGE_BASE_DIR, exist_ok=True)

POLICIES = {
    "visiting_hours.md": """# Hospital Visiting Hours Policy
## General Wards
Visiting hours for general medical and surgical wards are from 10:00 AM to 8:00 PM daily. Only two visitors are allowed per patient at a time to ensure a restful environment.
## Intensive Care Unit (ICU)
ICU visiting hours are strictly limited to 11:00 AM - 12:00 PM and 5:00 PM - 6:00 PM. Only immediate family members are permitted.
## Maternity Ward
Partners or designated support persons may visit 24/7. Other visitors are welcome between 2:00 PM and 7:00 PM. Children under 12 must be accompanied by an adult.
""",
    "cancellation_policy.md": """# Appointment Cancellation and No-Show Policy
## Cancellation Notice
We request that patients cancel or reschedule appointments at least 24 hours in advance. This allows us to offer the time slot to another patient in need of care.
## Late Cancellations and No-Shows
If you cancel with less than 24 hours' notice or fail to show up for an appointment, a fee of $50 may be charged to your account. 
Multiple no-shows (3 or more within a 12-month period) may result in restricted booking privileges, requiring same-day scheduling only.
""",
    "insurance_billing.md": """# Accepted Insurance and Billing Guidelines
## Accepted Insurances
We accept a wide range of health insurance plans including BlueCross BlueShield, Aetna, Cigna, UnitedHealthcare, Medicare, and Medicaid. Please verify network participation directly with your insurer before your visit.
## Copayments and Deductibles
All copayments are due at the time of service. Deductibles and coinsurance will be billed after your insurance company processes the claim.
## Payment Plans
We offer flexible, interest-free payment plans for outstanding balances over $200. Please contact the billing department at 555-0199 to set up an arrangement.
""",
    "parking_transportation.md": """# Parking and Public Transportation
## Patient and Visitor Parking
The main hospital garage is located on Oak Street. Parking is $2 per hour, with a maximum daily rate of $12. Valet parking is available at the main entrance for a flat fee of $15.
## Validation
Patients undergoing outpatient surgery or chemotherapy may receive validated parking (free of charge) at the respective clinic reception desks.
## Public Transit
The hospital is accessible via City Bus Routes 4 and 12, which stop directly outside the main entrance. The nearest subway station is Medical Center Station on the Blue Line.
""",
    "cafeteria_food.md": """# Cafeteria and Dining Options
## Main Cafeteria
Located on the ground floor, the Main Cafeteria is open daily from 6:30 AM to 8:00 PM, serving hot meals, a salad bar, and grab-and-go items.
## Coffee Shop
The espresso bar in the main lobby is open 24/7, offering coffee, pastries, and pre-packaged sandwiches.
## Patient Meals
In-patient meals are served at 7:30 AM (Breakfast), 12:00 PM (Lunch), and 5:30 PM (Dinner). Patients with dietary restrictions must inform their care team upon admission.
""",
    "emergency_services.md": """# Emergency Department Guidelines
Our Emergency Department (ED) operates 24/7. Patients are seen based on the severity of their condition (triage priority), not the order of arrival.
## When to Visit the ED
Seek immediate emergency care for chest pain, severe difficulty breathing, sudden weakness or numbness, severe bleeding, or major trauma.
## Urgent Care Alternative
For non-life-threatening issues such as minor sprains, mild fevers, or simple cuts, please consider visiting our Urgent Care Center on Elm Street, open 8:00 AM to 8:00 PM.
""",
    "medical_records.md": """# Requesting Medical Records
Patients have the right to access their complete medical records. 
## How to Request
Requests can be submitted via the online patient portal or by filling out a Release of Information (ROI) form at the Health Information Management office.
## Processing Time and Fees
Standard processing takes 5-7 business days. There is no fee for sending records directly to another healthcare provider. For personal copies, a fee of $0.25 per page may apply after the first 20 pages.
""",
    "wifi_electronics.md": """# Wi-Fi and Electronic Devices
## Free Wi-Fi
Free wireless internet is available throughout the hospital for patients and visitors. Connect to the "Hospital-Guest" network and accept the terms of service on the login page.
## Cell Phone Usage
Cell phones may be used in lobbies, cafeterias, and patient rooms. Please keep phones on vibrate and speak quietly. Phone use is prohibited in areas with sensitive medical equipment, such as the ICU and operating rooms.
""",
    "pharmacy_services.md": """# Outpatient Pharmacy Services
The hospital's outpatient pharmacy is located on the first floor near the main entrance.
## Hours of Operation
Monday - Friday: 8:00 AM - 9:00 PM
Weekends and Holidays: 9:00 AM - 5:00 PM
## Prescription Refills
Refills can be requested online via the patient portal, by calling the automated refill line, or in person. Please allow 24 hours for processing. We offer a free mail-delivery service for maintenance medications.
""",
    "patient_rights.md": """# Patient Rights and Responsibilities
## Your Rights
You have the right to receive respectful care, understand your medical condition, participate in treatment decisions, refuse treatment to the extent permitted by law, and expect privacy and confidentiality.
## Your Responsibilities
Patients are expected to provide accurate medical histories, follow the agreed-upon treatment plan, respect hospital staff and other patients, and fulfill financial obligations for the care received.
""",
    "smoking_policy.md": """# Smoke-Free Campus Policy
For the health and safety of our patients, staff, and visitors, our hospital is a 100% smoke-free and tobacco-free campus.
## Scope
This policy applies to all indoor spaces, parking garages, and outdoor grounds owned by the hospital. It includes cigarettes, e-cigarettes, vaping devices, and chewing tobacco.
## Support
Patients wishing to quit smoking during their stay can request nicotine replacement therapy and counseling from their care team.
""",
    "discharge_process.md": """# Hospital Discharge Process
## Standard Procedure
Discharge usually occurs between 10:00 AM and 1:00 PM. Your doctor will write a discharge order once you are medically cleared.
## Discharge Instructions
A nurse will provide written discharge instructions covering medications, diet, activity restrictions, and follow-up appointments. Do not leave without these instructions.
## Transportation
Patients must arrange their own transportation home. If you require medical transport or a taxi, our social work team can assist with arrangements.
""",
    "chaplain_services.md": """# Pastoral Care and Chaplain Services
We recognize the importance of spiritual well-being in the healing process.
## Multi-Faith Chapel
The hospital chapel is located on the second floor and is open 24 hours a day for quiet reflection, prayer, and meditation by people of all faiths.
## Requesting a Chaplain
Chaplains of various denominations are available upon request. To arrange a visit, please ask your nurse or call the Pastoral Care Office at extension 4433.
""",
    "visitor_guidelines.md": """# Visitor Conduct and Guidelines
To maintain a safe and healing environment, all visitors must adhere to the following rules:
- Do not visit if you are sick (e.g., have a cough, fever, or stomach bug).
- Wash your hands or use hand sanitizer before entering and after leaving a patient's room.
- Respect the privacy of all patients; do not loiter in the hallways.
- The hospital has zero tolerance for aggressive or abusive behavior towards staff. Security will escort non-compliant visitors off the premises.
""",
    "mri_safety.md": """# MRI Safety Guidelines
## Preparing for an MRI
Because the MRI machine uses a very strong magnet, no metal objects can enter the scan room. You must remove all jewelry, watches, hairpins, hearing aids, and clothing with metal zippers or snaps.
## Medical Implants
You must inform the technologist if you have a pacemaker, aneurysm clips, cochlear implants, or any other metal implants in your body. Some implants are unsafe for MRI environments.
## Claustrophobia
If you experience severe claustrophobia, inform your doctor prior to the appointment. They may prescribe a mild sedative to help you relax during the scan.
"""
}

def main():
    for filename, content in POLICIES.items():
        filepath = os.path.join(KNOWLEDGE_BASE_DIR, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Created: {filename}")
    print(f"\nSuccessfully generated {len(POLICIES)} realistic hospital policy documents.")

if __name__ == "__main__":
    main()
