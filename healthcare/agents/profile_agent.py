#!/usr/bin/env python3
"""
Profile Analysis Agent - Demographics & Risk Assessment
"""

import time
from typing import Dict, Any
from .base_agent import BaseHealthcareAgent

class ProfileAnalysisAgent(BaseHealthcareAgent):
    """Agent 1: Analyzes patient demographics and risk factors"""

    def __init__(self, data_path: str):
        super().__init__("Profile Analysis", data_path)

    def execute(self):
        """Analyze patient demographics and calculate risk scores"""
        self.status_update.emit(self.agent_name, "Loading patient data")
        self.progress_update.emit(self.agent_name, 20)

        # Load patient data files
        patients_dir = self.data_path / "patients"
        risk_analysis = {}

        patient_files = list(patients_dir.glob("*.json"))
        total_files = len(patient_files)

        for i, patient_file in enumerate(patient_files):
            patient_data = self.load_json_file(patient_file)
            if not patient_data:
                continue

            patient_id = patient_data.get("patient_id", "Unknown")
            self.status_update.emit(self.agent_name, f"Analyzing {patient_id}")

            # Perform risk analysis
            risk_score = self.calculate_risk_score(patient_data)
            demographic_analysis = self.analyze_demographics(patient_data)

            risk_analysis[patient_id] = {
                "risk_score": risk_score,
                "risk_level": self.categorize_risk(risk_score),
                "demographic_profile": demographic_analysis,
                "recommendations": self.generate_recommendations(risk_score, patient_data)
            }

            # Update progress
            progress = int(((i + 1) / total_files) * 80) + 20
            self.progress_update.emit(self.agent_name, progress)
            time.sleep(0.5)  # Simulate processing time

        self.result = {
            "analysis_type": "Profile Analysis",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "patients_analyzed": len(risk_analysis),
            "risk_analysis": risk_analysis
        }

        # Save results
        self.save_result(self.result, "profile_analysis_results.json")

    def calculate_risk_score(self, patient_data: Dict[str, Any]) -> float:
        """Calculate overall risk score based on patient factors"""
        score = 0.0

        # Age factor
        age = patient_data.get("personal_info", {}).get("age", 0)
        if age > 65:
            score += 3.0
        elif age > 50:
            score += 2.0
        elif age > 35:
            score += 1.0

        # Risk factors
        risk_factors = patient_data.get("risk_factors", {})

        if risk_factors.get("smoking", False):
            score += 2.5

        if risk_factors.get("alcohol") == "Heavy":
            score += 2.0
        elif risk_factors.get("alcohol") == "Moderate":
            score += 1.0

        # Family history
        family_history = risk_factors.get("family_history", [])
        score += len(family_history) * 0.5

        # Chronic conditions
        chronic_conditions = risk_factors.get("chronic_conditions", [])
        score += len(chronic_conditions) * 1.5

        # BMI from vital signs
        vital_signs = patient_data.get("vital_signs", {})
        bmi = vital_signs.get("bmi", 0)
        if bmi > 30:
            score += 2.0
        elif bmi > 25:
            score += 1.0

        return min(score, 10.0)  # Cap at 10

    def analyze_demographics(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze demographic factors"""
        personal_info = patient_data.get("personal_info", {})
        demographics = patient_data.get("demographics", {})

        return {
            "age_group": self.categorize_age(personal_info.get("age", 0)),
            "gender": personal_info.get("gender", "Unknown"),
            "ethnicity": demographics.get("ethnicity", "Unknown"),
            "occupation_risk": self.assess_occupation_risk(demographics.get("occupation", "")),
            "insurance_status": demographics.get("insurance", "Unknown")
        }

    def categorize_age(self, age: int) -> str:
        """Categorize age into groups"""
        if age < 18:
            return "Pediatric"
        elif age < 35:
            return "Young Adult"
        elif age < 50:
            return "Middle Age"
        elif age < 65:
            return "Pre-Senior"
        else:
            return "Senior"

    def assess_occupation_risk(self, occupation: str) -> str:
        """Assess occupational health risks"""
        high_risk_occupations = ["construction", "mining", "chemical", "manufacturing"]
        moderate_risk_occupations = ["teacher", "healthcare", "police", "firefighter"]

        occupation_lower = occupation.lower()

        for high_risk in high_risk_occupations:
            if high_risk in occupation_lower:
                return "High"

        for moderate_risk in moderate_risk_occupations:
            if moderate_risk in occupation_lower:
                return "Moderate"

        return "Low"

    def categorize_risk(self, risk_score: float) -> str:
        """Categorize risk level based on score"""
        if risk_score < 2.0:
            return "Low"
        elif risk_score < 4.0:
            return "Moderate"
        elif risk_score < 6.0:
            return "High"
        else:
            return "Very High"

    def generate_recommendations(self, risk_score: float, patient_data: Dict[str, Any]) -> list:
        """Generate recommendations based on risk analysis"""
        recommendations = []

        if risk_score > 5.0:
            recommendations.append("Schedule comprehensive health screening")
            recommendations.append("Consider specialist consultation")

        risk_factors = patient_data.get("risk_factors", {})

        if risk_factors.get("smoking", False):
            recommendations.append("Smoking cessation counseling")

        if len(risk_factors.get("chronic_conditions", [])) > 0:
            recommendations.append("Chronic disease management review")

        vital_signs = patient_data.get("vital_signs", {})
        if vital_signs.get("bmi", 0) > 25:
            recommendations.append("Nutritional counseling and weight management")

        if not recommendations:
            recommendations.append("Continue current preventive care")

        return recommendations