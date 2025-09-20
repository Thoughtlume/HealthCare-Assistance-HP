#!/usr/bin/env python3
"""
Medication Review Agent - Drug Interactions and Safety
"""

import time
from datetime import datetime, timedelta
from typing import Dict, Any, List
from .base_agent import BaseHealthcareAgent

class MedicationReviewAgent(BaseHealthcareAgent):
    """Agent 4: Reviews medications and checks for drug interactions"""

    def __init__(self, data_path: str):
        super().__init__("Medication Review", data_path)

        # Initialize drug interaction database
        self.drug_interactions = self.load_drug_interaction_database()
        self.drug_alerts = self.load_drug_alert_database()

    def execute(self):
        """Review medications and check for interactions"""
        self.status_update.emit(self.agent_name, "Loading medication data")
        self.progress_update.emit(self.agent_name, 20)

        medications_dir = self.data_path / "medications"
        medication_analysis = {}

        medication_files = list(medications_dir.glob("*.json"))
        total_files = len(medication_files)

        for i, medication_file in enumerate(medication_files):
            medication_data = self.load_json_file(medication_file)
            if not medication_data:
                continue

            patient_id = medication_data.get("patient_id", "Unknown")
            self.status_update.emit(self.agent_name, f"Reviewing medications for {patient_id}")

            # Perform medication analysis
            interaction_check = self.check_drug_interactions(medication_data)
            safety_alerts = self.generate_safety_alerts(medication_data)
            adherence_assessment = self.assess_medication_adherence(medication_data)

            medication_analysis[patient_id] = {
                "interaction_analysis": interaction_check,
                "safety_alerts": safety_alerts,
                "adherence_assessment": adherence_assessment,
                "medication_summary": self.summarize_medications(medication_data),
                "recommendations": self.generate_medication_recommendations(medication_data)
            }

            # Update progress
            progress = int(((i + 1) / total_files) * 80) + 20
            self.progress_update.emit(self.agent_name, progress)
            time.sleep(0.5)

        self.result = {
            "analysis_type": "Medication Review",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "patients_analyzed": len(medication_analysis),
            "medication_analysis": medication_analysis
        }

        self.save_result(self.result, "medication_analysis_results.json")

    def load_drug_interaction_database(self) -> Dict[str, List[str]]:
        """Load simplified drug interaction database"""
        return {
            "lisinopril": ["potassium supplements", "nsaids", "lithium"],
            "metformin": ["alcohol", "contrast dye", "diuretics"],
            "warfarin": ["aspirin", "nsaids", "antibiotics", "vitamin k"],
            "digoxin": ["diuretics", "quinidine", "verapamil"],
            "simvastatin": ["grapefruit", "cyclosporine", "gemfibrozil"],
            "amlodipine": ["simvastatin", "cyclosporine"],
            "aspirin": ["warfarin", "methotrexate", "alcohol"],
            "ibuprofen": ["lisinopril", "warfarin", "methotrexate"]
        }

    def load_drug_alert_database(self) -> Dict[str, Dict[str, Any]]:
        """Load drug-specific alerts and warnings"""
        return {
            "metformin": {
                "black_box_warning": False,
                "kidney_monitoring": True,
                "lactic_acidosis_risk": True
            },
            "warfarin": {
                "black_box_warning": True,
                "inr_monitoring": True,
                "bleeding_risk": True
            },
            "lisinopril": {
                "black_box_warning": False,
                "kidney_monitoring": True,
                "hyperkalemia_risk": True
            },
            "digoxin": {
                "black_box_warning": False,
                "level_monitoring": True,
                "toxicity_risk": True
            }
        }

    def check_drug_interactions(self, medication_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check for drug-drug interactions"""
        current_medications = medication_data.get("current_medications", [])

        interactions = {
            "major_interactions": [],
            "moderate_interactions": [],
            "minor_interactions": [],
            "total_interactions": 0
        }

        medication_names = [med.get("name", "").lower() for med in current_medications]

        # Check each medication against others
        for i, med1 in enumerate(medication_names):
            for j, med2 in enumerate(medication_names):
                if i != j:  # Don't compare with itself
                    interaction = self.find_interaction(med1, med2)
                    if interaction:
                        interactions[interaction["severity"]].append(interaction)
                        interactions["total_interactions"] += 1

        return interactions

    def find_interaction(self, drug1: str, drug2: str) -> Dict[str, Any]:
        """Find interaction between two drugs"""
        # Check direct interactions
        if drug1 in self.drug_interactions:
            for interacting_drug in self.drug_interactions[drug1]:
                if interacting_drug in drug2 or drug2 in interacting_drug:
                    return {
                        "drug1": drug1,
                        "drug2": drug2,
                        "severity": self.classify_interaction_severity(drug1, drug2),
                        "description": f"Potential interaction between {drug1} and {drug2}",
                        "recommendation": "Monitor closely or consider alternative"
                    }

        return None

    def classify_interaction_severity(self, drug1: str, drug2: str) -> str:
        """Classify interaction severity"""
        # High-risk combinations
        high_risk_pairs = [
            ("warfarin", "aspirin"),
            ("warfarin", "nsaids"),
            ("metformin", "contrast dye")
        ]

        moderate_risk_pairs = [
            ("lisinopril", "nsaids"),
            ("metformin", "alcohol"),
            ("digoxin", "diuretics")
        ]

        drug_pair = (drug1, drug2)
        reverse_pair = (drug2, drug1)

        if drug_pair in high_risk_pairs or reverse_pair in high_risk_pairs:
            return "major_interactions"
        elif drug_pair in moderate_risk_pairs or reverse_pair in moderate_risk_pairs:
            return "moderate_interactions"
        else:
            return "minor_interactions"

    def generate_safety_alerts(self, medication_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate medication safety alerts"""
        current_medications = medication_data.get("current_medications", [])
        alerts = []

        for medication in current_medications:
            med_name = medication.get("name", "").lower()

            # Check for specific drug alerts
            if med_name in self.drug_alerts:
                alert_info = self.drug_alerts[med_name]

                if alert_info.get("black_box_warning"):
                    alerts.append({
                        "type": "Black Box Warning",
                        "medication": medication.get("name"),
                        "severity": "Critical",
                        "message": f"{medication.get('name')} has FDA black box warning",
                        "action": "Review with physician immediately"
                    })

                if alert_info.get("kidney_monitoring"):
                    alerts.append({
                        "type": "Monitoring Required",
                        "medication": medication.get("name"),
                        "severity": "Medium",
                        "message": "Kidney function monitoring required",
                        "action": "Schedule laboratory tests"
                    })

                if alert_info.get("level_monitoring"):
                    alerts.append({
                        "type": "Drug Level Monitoring",
                        "medication": medication.get("name"),
                        "severity": "Medium",
                        "message": "Therapeutic drug level monitoring required",
                        "action": "Schedule blood level check"
                    })

            # Check for duration alerts
            start_date_str = medication.get("start_date", "")
            if start_date_str:
                try:
                    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
                    duration = (datetime.now() - start_date).days

                    # Long-term medication alerts
                    if duration > 365 and med_name in ["proton pump inhibitors", "benzodiazepines"]:
                        alerts.append({
                            "type": "Long-term Use Review",
                            "medication": medication.get("name"),
                            "severity": "Medium",
                            "message": f"Long-term use ({duration} days) - consider review",
                            "action": "Evaluate continued need"
                        })

                except ValueError:
                    pass

        return alerts

    def assess_medication_adherence(self, medication_data: Dict[str, Any]) -> Dict[str, Any]:
        """Assess medication adherence patterns"""
        current_medications = medication_data.get("current_medications", [])
        medication_history = medication_data.get("medication_history", [])

        assessment = {
            "total_current_medications": len(current_medications),
            "polypharmacy_risk": len(current_medications) >= 5,
            "medication_burden": self.calculate_medication_burden(current_medications),
            "discontinued_medications": len(medication_history),
            "adherence_risk_factors": []
        }

        # Check for adherence risk factors
        if len(current_medications) >= 5:
            assessment["adherence_risk_factors"].append("Polypharmacy (5+ medications)")

        # Check for complex dosing
        complex_dosing = sum(1 for med in current_medications
                           if "twice daily" in med.get("frequency", "").lower() or
                              "three times" in med.get("frequency", "").lower())

        if complex_dosing >= 2:
            assessment["adherence_risk_factors"].append("Complex dosing schedules")

        # Check for recent medication changes
        recent_starts = sum(1 for med in current_medications
                          if self.is_recent_start(med.get("start_date", "")))

        if recent_starts >= 2:
            assessment["adherence_risk_factors"].append("Recent medication changes")

        return assessment

    def calculate_medication_burden(self, medications: List[Dict[str, Any]]) -> str:
        """Calculate overall medication burden"""
        total_meds = len(medications)

        if total_meds == 0:
            return "None"
        elif total_meds <= 2:
            return "Low"
        elif total_meds <= 4:
            return "Moderate"
        elif total_meds <= 7:
            return "High"
        else:
            return "Very High"

    def is_recent_start(self, start_date_str: str) -> bool:
        """Check if medication was started recently"""
        if not start_date_str:
            return False

        try:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
            return (datetime.now() - start_date).days <= 30
        except ValueError:
            return False

    def summarize_medications(self, medication_data: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize medication profile"""
        current_medications = medication_data.get("current_medications", [])

        # Categorize medications by therapeutic class
        categories = {
            "cardiovascular": ["lisinopril", "amlodipine", "metoprolol", "simvastatin"],
            "diabetes": ["metformin", "insulin", "glipizide"],
            "pain_management": ["ibuprofen", "acetaminophen", "tramadol"],
            "mental_health": ["sertraline", "lorazepam", "risperidone"],
            "other": []
        }

        medication_categories = {cat: [] for cat in categories.keys()}

        for medication in current_medications:
            med_name = medication.get("name", "").lower()
            categorized = False

            for category, drugs in categories.items():
                if category != "other" and any(drug in med_name for drug in drugs):
                    medication_categories[category].append(medication.get("name"))
                    categorized = True
                    break

            if not categorized:
                medication_categories["other"].append(medication.get("name"))

        return {
            "total_medications": len(current_medications),
            "by_category": medication_categories,
            "prescribers": list(set(med.get("prescriber", "") for med in current_medications)),
            "most_recent_addition": self.find_most_recent_medication(current_medications)
        }

    def find_most_recent_medication(self, medications: List[Dict[str, Any]]) -> str:
        """Find most recently added medication"""
        if not medications:
            return "None"

        most_recent = max(medications,
                         key=lambda x: x.get("start_date", "1900-01-01"))
        return most_recent.get("name", "Unknown")

    def generate_medication_recommendations(self, medication_data: Dict[str, Any]) -> List[str]:
        """Generate medication management recommendations"""
        recommendations = []
        current_medications = medication_data.get("current_medications", [])

        # Polypharmacy recommendations
        if len(current_medications) >= 5:
            recommendations.append("Consider medication reconciliation and deprescribing review")

        # Interaction recommendations
        interactions = self.check_drug_interactions(medication_data)
        if interactions["major_interactions"]:
            recommendations.append("Review major drug interactions with pharmacist")

        # Monitoring recommendations
        monitoring_meds = [med for med in current_medications
                          if med.get("name", "").lower() in self.drug_alerts]
        if monitoring_meds:
            recommendations.append("Schedule required laboratory monitoring")

        # Generic recommendations
        if not recommendations:
            recommendations.append("Continue current medication regimen with regular monitoring")

        return recommendations