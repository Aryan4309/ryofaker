"""
Healthcare Workflow Integration Test
====================================

End-to-end test for healthcare data generation.
"""

import pytest
from faker import Faker
from datetime import datetime, date


class TestHealthcareWorkflow:
    """Test complete healthcare data generation workflow."""
    
    def test_generate_patients(self):
        """Test generating patient data."""
        fake = Faker()
        
        patients = []
        for _ in range(100):
            patients.append({
                'id': fake.uuid4(),
                'mrn': fake.bothify(text='MRN-########'),  # Medical Record Number
                'name': fake.name(),
                'dob': fake.date_of_birth(minimum_age=0, maximum_age=100),
                'gender': fake.random_element(elements=['M', 'F', 'O']),
                'phone': fake.phone_number(),
                'address': fake.address(),
            })
        
        # Verify data
        assert len(patients) == 100
        assert all('mrn' in p for p in patients)
        assert all(isinstance(p['dob'], date) for p in patients)
    
    def test_generate_doctors(self):
        """Test generating doctor data."""
        fake = Faker()
        
        doctors = []
        specialties = ['Cardiology', 'Neurology', 'Pediatrics', 'Orthopedics', 'Oncology']
        
        for _ in range(20):
            doctors.append({
                'id': fake.uuid4(),
                'npi': fake.bothify(text='##########'),  # National Provider Identifier
                'name': fake.name(),
                'specialty': fake.random_element(elements=specialties),
                'license_number': fake.bothify(text='MD-#####'),
            })
        
        assert len(doctors) == 20
        assert all('npi' in d for d in doctors)
        assert all('specialty' in d for d in doctors)
    
    def test_generate_appointments_with_relationships(self):
        """Test appointment generation with patient and doctor relationships."""
        fake = Faker()
        
        # Generate patients first
        patients = []
        for _ in range(100):
            patients.append({
                'id': fake.uuid4(),
                'name': fake.name(),
            })
        
        patient_ids = [p['id'] for p in patients]
        
        # Generate doctors
        doctors = []
        for _ in range(20):
            doctors.append({
                'id': fake.uuid4(),
                'name': fake.name(),
            })
        
        doctor_ids = [d['id'] for d in doctors]
        
        # Generate appointments with foreign keys
        appointments = []
        statuses = ['scheduled', 'completed', 'cancelled', 'no-show']
        
        for _ in range(300):
            appointments.append({
                'id': fake.uuid4(),
                'patient_id': fake.random_element(elements=patient_ids),
                'doctor_id': fake.random_element(elements=doctor_ids),
                'appointment_date': fake.date_time_this_month(),
                'status': fake.random_element(elements=statuses),
                'notes': fake.text(max_nb_chars=200),
            })
        
        # Verify relationships
        assert len(appointments) == 300
        appointment_patient_ids = {a['patient_id'] for a in appointments}
        assert appointment_patient_ids.issubset(set(patient_ids))
        
        appointment_doctor_ids = {a['doctor_id'] for a in appointments}
        assert appointment_doctor_ids.issubset(set(doctor_ids))
    
    def test_generate_diagnoses(self):
        """Test generating diagnosis data with ICD-10 codes."""
        fake = Faker()
        
        # Generate appointments first
        appointments = []
        for _ in range(300):
            appointments.append({
                'id': fake.uuid4(),
                'appointment_date': fake.date_time_this_month(),
            })
        
        appointment_ids = [a['id'] for a in appointments]
        
        # Generate diagnoses
        diagnoses = []
        for _ in range(250):
            diagnoses.append({
                'id': fake.uuid4(),
                'appointment_id': fake.random_element(elements=appointment_ids),
                'icd10_code': fake.bothify(text='?##.##'),  # ICD-10 format: A12.34
                'description': fake.sentence(nb_words=10),
                'severity': fake.random_element(elements=['mild', 'moderate', 'severe']),
            })
        
        # Verify relationships
        assert len(diagnoses) == 250
        diagnosis_appointment_ids = {d['appointment_id'] for d in diagnoses}
        assert diagnosis_appointment_ids.issubset(set(appointment_ids))
    
    def test_full_healthcare_schema(self):
        """Test generating complete healthcare dataset with all relationships."""
        fake = Faker()
        
        # 1. Generate patients
        patients = []
        for _ in range(100):
            patients.append({
                'id': fake.uuid4(),
                'mrn': fake.bothify(text='MRN-########'),
                'name': fake.name(),
                'dob': fake.date_of_birth(minimum_age=0, maximum_age=100),
                'gender': fake.random_element(elements=['M', 'F', 'O']),
                'phone': fake.phone_number(),
                'email': fake.email(),
            })
        
        patient_ids = [p['id'] for p in patients]
        
        # 2. Generate doctors
        doctors = []
        specialties = ['Cardiology', 'Neurology', 'Pediatrics', 'Orthopedics']
        for _ in range(20):
            doctors.append({
                'id': fake.uuid4(),
                'npi': fake.bothify(text='##########'),
                'name': fake.name(),
                'specialty': fake.random_element(elements=specialties),
            })
        
        doctor_ids = [d['id'] for d in doctors]
        
        # 3. Generate appointments
        appointments = []
        for _ in range(300):
            appointments.append({
                'id': fake.uuid4(),
                'patient_id': fake.random_element(elements=patient_ids),
                'doctor_id': fake.random_element(elements=doctor_ids),
                'appointment_date': fake.date_time_this_month(),
                'status': fake.random_element(elements=['scheduled', 'completed', 'cancelled']),
            })
        
        appointment_ids = [a['id'] for a in appointments]
        
        # 4. Generate diagnoses
        diagnoses = []
        for _ in range(250):
            diagnoses.append({
                'id': fake.uuid4(),
                'appointment_id': fake.random_element(elements=appointment_ids),
                'icd10_code': fake.bothify(text='?##.##'),
                'description': fake.text(max_nb_chars=100),
            })
        
        # Verify data integrity
        assert len(patients) == 100
        assert len(doctors) == 20
        assert len(appointments) == 300
        assert len(diagnoses) == 250
        
        # Verify all relationships
        for appointment in appointments:
            assert appointment['patient_id'] in patient_ids
            assert appointment['doctor_id'] in doctor_ids
        
        for diagnosis in diagnoses:
            assert diagnosis['appointment_id'] in appointment_ids
    
    def test_generate_prescriptions(self):
        """Test generating prescription data."""
        fake = Faker()
        
        # Generate appointments
        appointments = []
        for _ in range(100):
            appointments.append({
                'id': fake.uuid4(),
            })
        
        appointment_ids = [a['id'] for a in appointments]
        
        # Generate prescriptions
        prescriptions = []
        medications = ['Aspirin', 'Ibuprofen', 'Amoxicillin', 'Lisinopril', 'Metformin']
        
        for _ in range(150):
            prescriptions.append({
                'id': fake.uuid4(),
                'appointment_id': fake.random_element(elements=appointment_ids),
                'medication': fake.random_element(elements=medications),
                'dosage': fake.bothify(text='### mg'),
                'frequency': fake.random_element(elements=['once daily', 'twice daily', 'three times daily']),
                'duration': fake.random_int(min=7, max=90),  # days
                'refills': fake.random_int(min=0, max=5),
            })
        
        assert len(prescriptions) == 150
        assert all('medication' in p for p in prescriptions)
    
    def test_generate_vitals(self):
        """Test generating patient vital signs data."""
        fake = Faker()
        
        # Generate patients
        patients = []
        for _ in range(50):
            patients.append({
                'id': fake.uuid4(),
            })
        
        patient_ids = [p['id'] for p in patients]
        
        # Generate vital signs
        vitals = []
        for _ in range(200):
            vitals.append({
                'id': fake.uuid4(),
                'patient_id': fake.random_element(elements=patient_ids),
                'recorded_at': fake.date_time_this_year(),
                'blood_pressure_systolic': fake.random_int(min=90, max=180),
                'blood_pressure_diastolic': fake.random_int(min=60, max=120),
                'heart_rate': fake.random_int(min=60, max=100),
                'temperature': round(fake.pyfloat(min_value=36.0, max_value=39.0), 1),
                'weight_kg': round(fake.pyfloat(min_value=40.0, max_value=150.0), 1),
                'height_cm': fake.random_int(min=140, max=200),
            })
        
        assert len(vitals) == 200
        assert all(90 <= v['blood_pressure_systolic'] <= 180 for v in vitals)
    
    def test_generate_lab_results(self):
        """Test generating laboratory test results."""
        fake = Faker()
        
        # Generate appointments
        appointments = []
        for _ in range(100):
            appointments.append({
                'id': fake.uuid4(),
            })
        
        appointment_ids = [a['id'] for a in appointments]
        
        # Generate lab results
        lab_results = []
        test_types = ['Blood Count', 'Metabolic Panel', 'Lipid Panel', 'Thyroid Panel']
        
        for _ in range(200):
            lab_results.append({
                'id': fake.uuid4(),
                'appointment_id': fake.random_element(elements=appointment_ids),
                'test_type': fake.random_element(elements=test_types),
                'test_date': fake.date_time_this_month(),
                'result_value': str(fake.pydecimal(left_digits=2, right_digits=2, positive=True)),
                'unit': fake.random_element(elements=['mg/dL', 'mmol/L', 'g/dL']),
                'normal_range': fake.bothify(text='##-## mg/dL'),
                'status': fake.random_element(elements=['normal', 'abnormal', 'critical']),
            })
        
        assert len(lab_results) == 200
        assert all('test_type' in lr for lr in lab_results)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
