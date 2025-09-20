#!/usr/bin/env python3
"""
Medical Imaging Agent - X-ray/MRI/CT Scan Analysis
"""

import time
from datetime import datetime, timedelta
from typing import Dict, Any, List
from .base_agent import BaseHealthcareAgent

class MedicalImagingAgent(BaseHealthcareAgent):
    """Agent 3: Analyzes medical imaging studies"""

    def __init__(self, data_path: str):
        super().__init__("Medical Imaging", data_path)

    def execute(self):
        """Analyze medical imaging studies and findings"""
        self.status_update.emit(self.agent_name, "Loading imaging studies")
        self.progress_update.emit(self.agent_name, 20)

        imaging_dir = self.data_path / "imaging"
        imaging_analysis = {}

        imaging_files = list(imaging_dir.glob("*.json"))
        total_files = len(imaging_files)

        for i, imaging_file in enumerate(imaging_files):
            imaging_data = self.load_json_file(imaging_file)
            if not imaging_data:
                continue

            patient_id = imaging_data.get("patient_id", "Unknown")
            self.status_update.emit(self.agent_name, f"Analyzing imaging for {patient_id}")

            # Perform imaging analysis
            study_summary = self.summarize_studies(imaging_data)
            findings_analysis = self.analyze_findings(imaging_data)
            follow_up_needs = self.assess_follow_up_needs(imaging_data)

            imaging_analysis[patient_id] = {
                "study_summary": study_summary,
                "findings_analysis": findings_analysis,
                "follow_up_recommendations": follow_up_needs,
                "imaging_timeline": self.create_imaging_timeline(imaging_data),
                "critical_findings": self.identify_critical_findings(imaging_data)
            }

            # Update progress
            progress = int(((i + 1) / total_files) * 80) + 20
            self.progress_update.emit(self.agent_name, progress)
            time.sleep(0.5)

        self.result = {
            "analysis_type": "Medical Imaging Analysis",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "patients_analyzed": len(imaging_analysis),
            "imaging_analysis": imaging_analysis
        }

        self.save_result(self.result, "imaging_analysis_results.json")

    def summarize_studies(self, imaging_data: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize imaging studies for the patient"""
        studies = imaging_data.get("imaging_studies", [])
        pending_studies = imaging_data.get("pending_studies", [])

        study_types = {}
        for study in studies:
            study_type = study.get("type", "Unknown")
            if study_type not in study_types:
                study_types[study_type] = 0
            study_types[study_type] += 1

        return {
            "total_studies": len(studies),
            "study_types": study_types,
            "pending_studies": len(pending_studies),
            "most_recent_study": studies[-1].get("date") if studies else None,
            "study_frequency": self.calculate_study_frequency(studies)
        }

    def calculate_study_frequency(self, studies: List[Dict[str, Any]]) -> str:
        """Calculate how frequently patient gets imaging"""
        if len(studies) < 2:
            return "Insufficient data"

        dates = [datetime.strptime(study.get("date", "2020-01-01"), "%Y-%m-%d") for study in studies]
        dates.sort()

        if len(dates) >= 2:
            total_days = (dates[-1] - dates[0]).days
            avg_interval = total_days / (len(dates) - 1) if len(dates) > 1 else 0

            if avg_interval < 30:
                return "Very frequent (monthly)"
            elif avg_interval < 90:
                return "Frequent (quarterly)"
            elif avg_interval < 180:
                return "Regular (semi-annual)"
            elif avg_interval < 365:
                return "Annual"
            else:
                return "Infrequent"

        return "Single study"

    def analyze_findings(self, imaging_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze imaging findings for patterns and concerns"""
        studies = imaging_data.get("imaging_studies", [])

        findings_analysis = {
            "normal_studies": 0,
            "abnormal_studies": 0,
            "concerning_findings": [],
            "improvement_trends": [],
            "monitoring_needs": []
        }

        for study in studies:
            findings = study.get("findings", "").lower()
            impression = study.get("impression", "").lower()

            # Classify as normal or abnormal
            if any(normal_term in findings + impression for normal_term in
                   ["normal", "clear", "no abnormalities", "unremarkable"]):
                findings_analysis["normal_studies"] += 1
            else:
                findings_analysis["abnormal_studies"] += 1

                # Look for concerning findings
                concerning_terms = [
                    "mass", "tumor", "nodule", "lesion", "obstruction",
                    "fracture", "bleeding", "enlarged", "suspicious"
                ]

                for term in concerning_terms:
                    if term in findings + impression:
                        findings_analysis["concerning_findings"].append({
                            "study_date": study.get("date"),
                            "study_type": study.get("type"),
                            "finding": term,
                            "details": study.get("impression")
                        })

        return findings_analysis

    def assess_follow_up_needs(self, imaging_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Assess what follow-up imaging might be needed"""
        studies = imaging_data.get("imaging_studies", [])
        pending_studies = imaging_data.get("pending_studies", [])

        follow_up_recommendations = []

        # Check for routine screening needs
        current_date = datetime.now()

        # Check for mammogram needs (for applicable patients)
        mammogram_studies = [s for s in studies if "mammogram" in s.get("type", "").lower()]
        if mammogram_studies:
            last_mammogram = max(mammogram_studies, key=lambda x: x.get("date", ""))
            last_date = datetime.strptime(last_mammogram.get("date", "2020-01-01"), "%Y-%m-%d")

            if current_date - last_date > timedelta(days=365):
                follow_up_recommendations.append({
                    "type": "Routine Mammogram",
                    "urgency": "Routine",
                    "reason": "Annual screening due",
                    "days_overdue": (current_date - last_date).days - 365
                })

        # Check for follow-up of abnormal findings
        for study in studies:
            impression = study.get("impression", "").lower()
            if any(term in impression for term in ["follow-up", "repeat", "monitor"]):
                follow_up_recommendations.append({
                    "type": f"Follow-up {study.get('type')}",
                    "urgency": "Recommended",
                    "reason": "Follow-up of previous findings",
                    "original_date": study.get("date"),
                    "original_finding": study.get("impression")
                })

        # Add pending studies
        for pending in pending_studies:
            follow_up_recommendations.append({
                "type": pending.get("type"),
                "urgency": "Scheduled",
                "reason": pending.get("indication"),
                "scheduled_date": pending.get("scheduled_date"),
                "ordering_physician": pending.get("ordering_physician")
            })

        return follow_up_recommendations

    def create_imaging_timeline(self, imaging_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create chronological timeline of imaging studies"""
        studies = imaging_data.get("imaging_studies", [])

        timeline = []
        for study in studies:
            timeline.append({
                "date": study.get("date"),
                "type": study.get("type"),
                "indication": study.get("indication"),
                "result": "Normal" if any(term in study.get("impression", "").lower()
                                       for term in ["normal", "unremarkable"]) else "Abnormal",
                "priority": study.get("priority", "Routine")
            })

        # Sort by date
        timeline.sort(key=lambda x: x.get("date", ""))
        return timeline

    def identify_critical_findings(self, imaging_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify critical or urgent findings that need immediate attention"""
        studies = imaging_data.get("imaging_studies", [])
        critical_findings = []

        critical_terms = [
            "acute", "urgent", "immediate", "emergency", "critical",
            "hemorrhage", "perforation", "obstruction", "embolism"
        ]

        for study in studies:
            findings = study.get("findings", "").lower()
            impression = study.get("impression", "").lower()
            priority = study.get("priority", "").lower()

            is_critical = False

            # Check for critical terms in findings
            for term in critical_terms:
                if term in findings + impression:
                    is_critical = True
                    break

            # Check for STAT priority
            if "stat" in priority:
                is_critical = True

            if is_critical:
                critical_findings.append({
                    "study_date": study.get("date"),
                    "study_type": study.get("type"),
                    "findings": study.get("findings"),
                    "impression": study.get("impression"),
                    "radiologist": study.get("radiologist"),
                    "priority": study.get("priority"),
                    "action_required": "Immediate physician review"
                })

        return critical_findings