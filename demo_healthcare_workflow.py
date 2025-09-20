#!/usr/bin/env python3
"""
Healthcare Workflow Demo - Live Execution
Demonstrates the 7-agent healthcare system in action
"""

import sys
import json
import time
import threading
from pathlib import Path
from datetime import datetime

# Add healthcare to path
healthcare_dir = Path(__file__).parent / "healthcare"
sys.path.insert(0, str(healthcare_dir))

class HealthcareWorkflowDemo:
    """Live demonstration of healthcare workflow"""

    def __init__(self):
        self.data_dir = healthcare_dir / "data"
        self.results = {}
        self.patients = []

    def print_header(self, text, char="="):
        """Print formatted header"""
        print(f"\n{char * 60}")
        print(f"🏥 {text}")
        print(f"{char * 60}")

    def print_phase(self, phase_num, phase_name):
        """Print phase header"""
        print(f"\n🔄 PHASE {phase_num}: {phase_name}")
        print("-" * 50)

    def load_patient_data(self):
        """Phase 1: Load patient data"""
        self.print_phase(1, "NIGHT AUTOMATION - LOADING PATIENT DATA")

        patients_dir = self.data_dir / "patients"
        patient_files = list(patients_dir.glob("*.json"))

        print(f"📁 Found {len(patient_files)} patient files")

        for file in patient_files:
            with open(file, 'r') as f:
                patient_data = json.load(f)
                self.patients.append(patient_data)
                patient_id = patient_data.get('patient_id', 'Unknown')
                name = patient_data.get('personal_info', {}).get('name', 'Unknown')
                print(f"  ✓ Loaded {patient_id}: {name}")
                time.sleep(0.5)

        print(f"✅ Patient data loading complete: {len(self.patients)} patients")

    def run_profile_analysis(self):
        """Agent 1: Profile Analysis"""
        print(f"\n🧬 AGENT 1: Profile Analysis - Demographics & Risk")
        print("   Processing patient demographics and risk factors...")

        for patient in self.patients:
            patient_id = patient.get('patient_id')
            age = patient.get('personal_info', {}).get('age', 0)
            risk_factors = patient.get('risk_factors', {})

            # Calculate risk score
            risk_score = 0.0
            if age > 50:
                risk_score += 2.0
            if risk_factors.get('smoking'):
                risk_score += 2.5
            risk_score += len(risk_factors.get('chronic_conditions', [])) * 1.5

            risk_level = "High" if risk_score > 4 else "Moderate" if risk_score > 2 else "Low"

            print(f"     {patient_id}: Age {age}, Risk Score {risk_score:.1f} ({risk_level})")

            if patient_id not in self.results:
                self.results[patient_id] = {}
            self.results[patient_id]['profile'] = {
                'risk_score': risk_score,
                'risk_level': risk_level,
                'age': age
            }

            time.sleep(0.3)

        print("   ✅ Profile analysis complete")

    def run_history_analysis(self):
        """Agent 2: History Analysis"""
        print(f"\n📋 AGENT 2: History Analysis - Medical Records")
        print("   Analyzing medical history and trends...")

        for patient in self.patients:
            patient_id = patient.get('patient_id')

            # Load medical history
            history_file = self.data_dir / "medical_records" / f"{patient_id}_history.json"
            if history_file.exists():
                with open(history_file, 'r') as f:
                    history_data = json.load(f)

                medical_history = history_data.get('medical_history', [])
                lab_results = history_data.get('lab_results', [])

                # Analyze trends
                alerts = []
                if lab_results:
                    latest_labs = lab_results[-1].get('tests', {})
                    if 'glucose' in latest_labs:
                        glucose = float(latest_labs['glucose'].split()[0])
                        if glucose > 126:
                            alerts.append("Elevated glucose levels")
                    if 'cholesterol_total' in latest_labs:
                        cholesterol = float(latest_labs['cholesterol_total'].split()[0])
                        if cholesterol > 240:
                            alerts.append("High cholesterol")

                print(f"     {patient_id}: {len(medical_history)} visits, {len(alerts)} alerts")
                if alerts:
                    for alert in alerts:
                        print(f"       ⚠️  {alert}")

                self.results[patient_id]['history'] = {
                    'visits': len(medical_history),
                    'alerts': alerts
                }

            time.sleep(0.4)

        print("   ✅ History analysis complete")

    def run_imaging_analysis(self):
        """Agent 3: Imaging Analysis"""
        print(f"\n📸 AGENT 3: Medical Imaging - X-ray/MRI/CT Analysis")
        print("   Reviewing imaging studies and findings...")

        for patient in self.patients:
            patient_id = patient.get('patient_id')

            # Load imaging data
            imaging_file = self.data_dir / "imaging" / f"{patient_id}_imaging.json"
            if imaging_file.exists():
                with open(imaging_file, 'r') as f:
                    imaging_data = json.load(f)

                studies = imaging_data.get('imaging_studies', [])
                pending = imaging_data.get('pending_studies', [])

                critical_findings = []
                for study in studies:
                    impression = study.get('impression', '').lower()
                    if any(term in impression for term in ['critical', 'urgent', 'acute']):
                        critical_findings.append(study.get('type'))

                print(f"     {patient_id}: {len(studies)} studies, {len(pending)} pending")
                if critical_findings:
                    print(f"       🚨 Critical: {', '.join(critical_findings)}")

                self.results[patient_id]['imaging'] = {
                    'studies': len(studies),
                    'pending': len(pending),
                    'critical': critical_findings
                }

            time.sleep(0.3)

        print("   ✅ Imaging analysis complete")

    def run_medication_review(self):
        """Agent 4: Medication Review"""
        print(f"\n💊 AGENT 4: Medication Review - Drug Interactions")
        print("   Checking medications and interactions...")

        interactions_db = {
            'lisinopril': ['nsaids', 'potassium'],
            'metformin': ['alcohol', 'contrast'],
            'warfarin': ['aspirin', 'nsaids']
        }

        for patient in self.patients:
            patient_id = patient.get('patient_id')

            # Load medication data
            med_file = self.data_dir / "medications" / f"{patient_id}_medications.json"
            if med_file.exists():
                with open(med_file, 'r') as f:
                    med_data = json.load(f)

                current_meds = med_data.get('current_medications', [])
                med_names = [med.get('name', '').lower() for med in current_meds]

                interactions = []
                for med in med_names:
                    if med in interactions_db:
                        for other_med in med_names:
                            if any(interaction in other_med for interaction in interactions_db[med]):
                                interactions.append(f"{med} + {other_med}")

                print(f"     {patient_id}: {len(current_meds)} medications")
                if interactions:
                    print(f"       ⚠️  Interactions: {', '.join(interactions)}")
                else:
                    print(f"       ✓ No major interactions")

                self.results[patient_id]['medications'] = {
                    'count': len(current_meds),
                    'interactions': interactions
                }

            time.sleep(0.3)

        print("   ✅ Medication review complete")

    def run_data_consolidation(self):
        """Agent 5: Data Consolidation"""
        self.print_phase(2, "DATA CONSOLIDATION")
        print(f"🔄 AGENT 5: Data Consolidation - Synthesizing Results")
        print("   Consolidating all agent data...")

        consolidated_patients = {}

        for patient_id, results in self.results.items():
            # Calculate overall priority
            priority_score = 0

            if results.get('profile', {}).get('risk_level') == 'High':
                priority_score += 3
            elif results.get('profile', {}).get('risk_level') == 'Moderate':
                priority_score += 2

            if results.get('history', {}).get('alerts'):
                priority_score += len(results['history']['alerts'])

            if results.get('imaging', {}).get('critical'):
                priority_score += 3

            if results.get('medications', {}).get('interactions'):
                priority_score += 2

            # Determine priority level
            if priority_score >= 6:
                priority = "URGENT"
            elif priority_score >= 4:
                priority = "High Priority"
            elif priority_score >= 2:
                priority = "Moderate Priority"
            else:
                priority = "Routine"

            consolidated_patients[patient_id] = {
                'priority': priority,
                'priority_score': priority_score,
                'summary': results
            }

            print(f"     {patient_id}: Priority {priority} (Score: {priority_score})")

        self.results['consolidated'] = consolidated_patients
        print("   ✅ Data consolidation complete")

    def run_staff_availability(self):
        """Agent 6: Staff Availability"""
        print(f"\n👥 AGENT 6: Staff Availability Check")
        print("   Checking staff schedules and capacity...")

        # Simulate staff availability check
        staff_status = {
            "Dr. Emily Wilson": {"available_slots": 8, "current_load": 15},
            "Dr. Lisa Rodriguez": {"available_slots": 12, "current_load": 18},
            "Dr. Michael Chen": {"available_slots": 6, "current_load": 8}
        }

        print("   Staff Availability Report:")
        for doctor, status in staff_status.items():
            utilization = (status['current_load'] / (status['current_load'] + status['available_slots'])) * 100
            print(f"     {doctor}: {utilization:.1f}% utilized, {status['available_slots']} slots available")

        self.results['staff_availability'] = staff_status
        time.sleep(1)
        print("   ✅ Staff availability check complete")

    def run_visit_summary(self):
        """Agent 7: Visit Summary"""
        print(f"\n📝 AGENT 7: Visit Summary Preparation")
        print("   Preparing comprehensive visit summaries...")

        consolidated = self.results.get('consolidated', {})

        print("   Visit Summary Report:")
        for patient_id, data in consolidated.items():
            priority = data['priority']
            summary = data['summary']

            print(f"\n     📄 {patient_id} - {priority}")

            # Key findings
            findings = []
            if summary.get('profile', {}).get('risk_level') in ['High', 'Moderate']:
                findings.append(f"Risk level: {summary['profile']['risk_level']}")

            if summary.get('history', {}).get('alerts'):
                findings.extend(summary['history']['alerts'])

            if summary.get('imaging', {}).get('critical'):
                findings.extend([f"Critical imaging: {f}" for f in summary['imaging']['critical']])

            if summary.get('medications', {}).get('interactions'):
                findings.append("Drug interactions present")

            if findings:
                print(f"       Key Findings: {'; '.join(findings)}")
            else:
                print(f"       ✓ Routine visit - no critical findings")

            # Recommendations
            recommendations = []
            if priority == "URGENT":
                recommendations.append("Schedule immediate consultation")
            elif priority == "High Priority":
                recommendations.append("Schedule within 1 week")

            if summary.get('medications', {}).get('interactions'):
                recommendations.append("Review medication interactions")

            if recommendations:
                print(f"       Recommendations: {'; '.join(recommendations)}")

        time.sleep(1)
        print("\n   ✅ Visit summary preparation complete")

    def generate_final_report(self):
        """Generate final workflow report"""
        self.print_phase(3, "WORKFLOW COMPLETE - FINAL REPORT")

        consolidated = self.results.get('consolidated', {})

        # Summary statistics
        total_patients = len(consolidated)
        urgent_patients = sum(1 for data in consolidated.values() if data['priority'] == 'URGENT')
        high_priority = sum(1 for data in consolidated.values() if data['priority'] == 'High Priority')

        print(f"📊 WORKFLOW SUMMARY:")
        print(f"   Total Patients Processed: {total_patients}")
        print(f"   Urgent Cases: {urgent_patients}")
        print(f"   High Priority Cases: {high_priority}")
        print(f"   Analysis Duration: ~{len(consolidated) * 2} seconds")

        print(f"\n🎯 DOCTOR REVIEW QUEUE:")
        sorted_patients = sorted(consolidated.items(),
                               key=lambda x: x[1]['priority_score'],
                               reverse=True)

        for patient_id, data in sorted_patients:
            priority = data['priority']
            score = data['priority_score']
            icon = "🚨" if priority == "URGENT" else "⚠️" if priority == "High Priority" else "📋"
            print(f"   {icon} {patient_id}: {priority} (Score: {score})")

        print(f"\n✅ Healthcare workflow completed successfully!")
        print(f"📅 Ready for doctor review and patient scheduling")

    def run_workflow(self):
        """Execute the complete healthcare workflow"""
        self.print_header("HEALTHCARE AI AGENT SYSTEM - LIVE EXECUTION")
        print(f"🤖 Starting 7-agent autonomous healthcare workflow...")
        print(f"⏰ Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        try:
            # Phase 1: Data Loading
            self.load_patient_data()

            # Phase 2: Parallel Agent Processing
            self.print_phase(2, "PARALLEL AGENT PROCESSING")
            print("🔄 Running 4 agents in parallel...")

            # Simulate parallel execution with threading
            agents = [
                self.run_profile_analysis,
                self.run_history_analysis,
                self.run_imaging_analysis,
                self.run_medication_review
            ]

            threads = []
            for agent in agents:
                thread = threading.Thread(target=agent)
                threads.append(thread)
                thread.start()

            # Wait for all agents to complete
            for thread in threads:
                thread.join()

            print("\n✅ All parallel agents completed")

            # Phase 3: Consolidation
            self.run_data_consolidation()

            # Phase 4: Final Processing
            self.print_phase(3, "FINAL PROCESSING")
            self.run_staff_availability()
            self.run_visit_summary()

            # Final Report
            self.generate_final_report()

        except Exception as e:
            print(f"❌ Error in workflow execution: {e}")
            import traceback
            traceback.print_exc()

def main():
    """Main execution"""
    demo = HealthcareWorkflowDemo()
    demo.run_workflow()

if __name__ == "__main__":
    main()