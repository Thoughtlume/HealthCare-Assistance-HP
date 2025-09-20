#!/usr/bin/env python3
"""
History Analysis Agent - Medical Records Analysis
"""

import time
from datetime import datetime, timedelta
from typing import Dict, Any, List
from .base_agent import BaseHealthcareAgent

class HistoryAnalysisAgent(BaseHealthcareAgent):
    """Agent 2: Analyzes patient medical history and records"""

    def __init__(self, data_path: str):
        super().__init__("History Analysis", data_path)

    def execute(self):
        """Analyze medical history and identify patterns"""
        self.status_update.emit(self.agent_name, "Loading medical records")
        self.progress_update.emit(self.agent_name, 20)

        records_dir = self.data_path / "medical_records"
        history_analysis = {}

        record_files = list(records_dir.glob("*.json"))
        total_files = len(record_files)

        for i, record_file in enumerate(record_files):
            record_data = self.load_json_file(record_file)
            if not record_data:
                continue

            patient_id = record_data.get("patient_id", "Unknown")
            self.status_update.emit(self.agent_name, f"Analyzing history for {patient_id}")

            # Perform history analysis
            patterns = self.identify_patterns(record_data)
            trends = self.analyze_trends(record_data)
            alerts = self.generate_alerts(record_data)

            history_analysis[patient_id] = {
                "medical_patterns": patterns,
                "health_trends": trends,
                "clinical_alerts": alerts,
                "care_continuity": self.assess_care_continuity(record_data),
                "immunization_status": self.check_immunization_status(record_data)
            }

            # Update progress
            progress = int(((i + 1) / total_files) * 80) + 20
            self.progress_update.emit(self.agent_name, progress)
            time.sleep(0.5)

        self.result = {
            "analysis_type": "Medical History Analysis",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "records_analyzed": len(history_analysis),
            "history_analysis": history_analysis
        }

        self.save_result(self.result, "history_analysis_results.json")

    def identify_patterns(self, record_data: Dict[str, Any]) -> Dict[str, Any]:
        """Identify patterns in medical history"""
        medical_history = record_data.get("medical_history", [])

        patterns = {
            "chronic_conditions": [],
            "recurring_visits": [],
            "emergency_visits": 0,
            "preventive_care": [],
            "specialist_referrals": []
        }

        for visit in medical_history:
            visit_type = visit.get("type", "").lower()
            diagnosis = visit.get("diagnosis", "")

            # Track chronic conditions
            if any(chronic in diagnosis.lower() for chronic in ["diabetes", "hypertension", "arthritis", "asthma"]):
                if diagnosis not in patterns["chronic_conditions"]:
                    patterns["chronic_conditions"].append(diagnosis)

            # Count emergency visits
            if "emergency" in visit_type:
                patterns["emergency_visits"] += 1

            # Track preventive care
            if any(preventive in visit_type for preventive in ["annual", "routine", "screening", "checkup"]):
                patterns["preventive_care"].append({
                    "date": visit.get("date"),
                    "type": visit.get("type")
                })

        return patterns

    def analyze_trends(self, record_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze health trends over time"""
        lab_results = record_data.get("lab_results", [])
        trends = {
            "improving": [],
            "declining": [],
            "stable": []
        }

        if len(lab_results) >= 2:
            # Analyze key metrics trends
            latest_labs = lab_results[-1].get("tests", {}) if lab_results else {}
            previous_labs = lab_results[-2].get("tests", {}) if len(lab_results) > 1 else {}

            for metric, current_value in latest_labs.items():
                if metric in previous_labs:
                    previous_value = previous_labs[metric]
                    trend = self.calculate_trend(metric, previous_value, current_value)
                    trends[trend].append({
                        "metric": metric,
                        "current": current_value,
                        "previous": previous_value
                    })

        return trends

    def calculate_trend(self, metric: str, previous: str, current: str) -> str:
        """Calculate trend direction for lab values"""
        try:
            # Extract numeric values
            prev_num = float(previous.split()[0])
            curr_num = float(current.split()[0])

            # Define improvement criteria for different metrics
            improvement_metrics = ["hdl"]  # Higher is better
            decline_metrics = ["ldl", "cholesterol_total", "triglycerides", "glucose", "hba1c"]  # Lower is better

            if metric.lower() in improvement_metrics:
                if curr_num > prev_num * 1.05:  # 5% improvement threshold
                    return "improving"
                elif curr_num < prev_num * 0.95:
                    return "declining"
            elif metric.lower() in decline_metrics:
                if curr_num < prev_num * 0.95:  # 5% improvement threshold
                    return "improving"
                elif curr_num > prev_num * 1.05:
                    return "declining"

            return "stable"

        except (ValueError, IndexError):
            return "stable"

    def generate_alerts(self, record_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate clinical alerts based on medical history"""
        alerts = []
        medical_history = record_data.get("medical_history", [])

        # Check for overdue appointments
        if medical_history:
            last_visit = medical_history[-1]
            last_visit_date = datetime.strptime(last_visit.get("date", "2020-01-01"), "%Y-%m-%d")

            if datetime.now() - last_visit_date > timedelta(days=365):
                alerts.append({
                    "type": "Overdue Annual Checkup",
                    "severity": "Medium",
                    "message": "Patient overdue for annual checkup",
                    "days_overdue": (datetime.now() - last_visit_date).days
                })

        # Check lab values for critical ranges
        lab_results = record_data.get("lab_results", [])
        if lab_results:
            latest_labs = lab_results[-1].get("tests", {})
            alerts.extend(self.check_critical_values(latest_labs))

        return alerts

    def check_critical_values(self, lab_values: Dict[str, str]) -> List[Dict[str, Any]]:
        """Check for critical lab values"""
        alerts = []
        critical_ranges = {
            "glucose": (70, 200),  # mg/dL
            "cholesterol_total": (0, 240),  # mg/dL
            "ldl": (0, 160),  # mg/dL
            "triglycerides": (0, 200)  # mg/dL
        }

        for metric, (low, high) in critical_ranges.items():
            if metric in lab_values:
                try:
                    value = float(lab_values[metric].split()[0])
                    if value > high:
                        alerts.append({
                            "type": f"Elevated {metric.upper()}",
                            "severity": "High",
                            "message": f"{metric} level {value} exceeds normal range",
                            "value": value,
                            "normal_range": f"<{high}"
                        })
                    elif value < low and low > 0:
                        alerts.append({
                            "type": f"Low {metric.upper()}",
                            "severity": "Medium",
                            "message": f"{metric} level {value} below normal range",
                            "value": value,
                            "normal_range": f">{low}"
                        })
                except (ValueError, IndexError):
                    continue

        return alerts

    def assess_care_continuity(self, record_data: Dict[str, Any]) -> Dict[str, Any]:
        """Assess continuity of care"""
        medical_history = record_data.get("medical_history", [])
        providers = [visit.get("provider", "") for visit in medical_history]

        unique_providers = list(set(providers))
        primary_provider = max(set(providers), key=providers.count) if providers else "Unknown"

        return {
            "primary_provider": primary_provider,
            "total_providers": len(unique_providers),
            "provider_consistency": len(unique_providers) <= 2,  # Good if 2 or fewer providers
            "visit_frequency": len(medical_history)
        }

    def check_immunization_status(self, record_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check immunization status and due dates"""
        immunizations = record_data.get("immunizations", [])

        status = {
            "up_to_date": True,
            "due_vaccines": [],
            "recent_vaccines": []
        }

        # Check for recent vaccines (within last year)
        current_date = datetime.now()
        for vaccine in immunizations:
            vaccine_date = datetime.strptime(vaccine.get("date", "2020-01-01"), "%Y-%m-%d")
            if current_date - vaccine_date < timedelta(days=365):
                status["recent_vaccines"].append(vaccine.get("vaccine"))

        # Check for required vaccines
        required_vaccines = ["COVID-19", "Influenza", "Tdap"]
        for required in required_vaccines:
            if not any(required.lower() in vaccine.get("vaccine", "").lower() for vaccine in immunizations):
                status["due_vaccines"].append(required)
                status["up_to_date"] = False

        return status