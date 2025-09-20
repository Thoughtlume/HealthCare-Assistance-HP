#!/usr/bin/env python3
"""
Data Consolidation Agent - Synthesizes all agent results
"""

import time
import json
from typing import Dict, Any, List
from .base_agent import BaseHealthcareAgent

class DataConsolidationAgent(BaseHealthcareAgent):
    """Agent 5: Consolidates data from all other agents"""

    def __init__(self, data_path: str):
        super().__init__("Data Consolidation", data_path)
        self.agent_results = {}

    def set_agent_results(self, results: Dict[str, Dict[str, Any]]):
        """Set results from other agents"""
        self.agent_results = results

    def execute(self):
        """Consolidate all agent data into comprehensive patient summaries"""
        self.status_update.emit(self.agent_name, "Consolidating agent data")
        self.progress_update.emit(self.agent_name, 20)

        # Get all patient IDs from agent results
        all_patient_ids = set()
        for agent_result in self.agent_results.values():
            if isinstance(agent_result, dict):
                for key, value in agent_result.items():
                    if isinstance(value, dict) and any(pid.startswith('P') for pid in value.keys()):
                        all_patient_ids.update(value.keys())

        consolidated_data = {}
        total_patients = len(all_patient_ids)

        for i, patient_id in enumerate(all_patient_ids):
            self.status_update.emit(self.agent_name, f"Consolidating data for {patient_id}")

            patient_summary = self.create_patient_summary(patient_id)
            consolidated_data[patient_id] = patient_summary

            # Update progress
            progress = int(((i + 1) / total_patients) * 80) + 20
            self.progress_update.emit(self.agent_name, progress)
            time.sleep(0.3)

        self.result = {
            "analysis_type": "Data Consolidation",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "patients_processed": len(consolidated_data),
            "consolidated_data": consolidated_data,
            "summary_statistics": self.generate_summary_statistics(consolidated_data)
        }

        self.save_result(self.result, "consolidated_analysis_results.json")

    def create_patient_summary(self, patient_id: str) -> Dict[str, Any]:
        """Create comprehensive summary for a patient"""
        summary = {
            "patient_id": patient_id,
            "overall_risk_level": "Unknown",
            "priority_level": "Routine",
            "key_findings": [],
            "immediate_actions": [],
            "care_plan_recommendations": [],
            "agent_summaries": {}
        }

        # Extract data from each agent
        profile_data = self.extract_agent_data("profile_analysis", patient_id)
        history_data = self.extract_agent_data("history_analysis", patient_id)
        imaging_data = self.extract_agent_data("imaging_analysis", patient_id)
        medication_data = self.extract_agent_data("medication_analysis", patient_id)

        # Store individual agent summaries
        summary["agent_summaries"] = {
            "profile": profile_data,
            "history": history_data,
            "imaging": imaging_data,
            "medications": medication_data
        }

        # Determine overall risk level
        summary["overall_risk_level"] = self.calculate_overall_risk(
            profile_data, history_data, imaging_data, medication_data
        )

        # Generate key findings
        summary["key_findings"] = self.extract_key_findings(
            profile_data, history_data, imaging_data, medication_data
        )

        # Determine immediate actions
        summary["immediate_actions"] = self.determine_immediate_actions(
            profile_data, history_data, imaging_data, medication_data
        )

        # Generate care plan recommendations
        summary["care_plan_recommendations"] = self.generate_care_plan(
            profile_data, history_data, imaging_data, medication_data
        )

        # Set priority level
        summary["priority_level"] = self.determine_priority_level(summary)

        return summary

    def extract_agent_data(self, agent_type: str, patient_id: str) -> Dict[str, Any]:
        """Extract data for specific patient from agent results"""
        for agent_name, agent_result in self.agent_results.items():
            if agent_type in agent_name.lower():
                if isinstance(agent_result, dict):
                    analysis_key = next((key for key in agent_result.keys()
                                       if "analysis" in key.lower()), None)
                    if analysis_key and patient_id in agent_result[analysis_key]:
                        return agent_result[analysis_key][patient_id]
        return {}

    def calculate_overall_risk(self, profile_data: Dict, history_data: Dict,
                             imaging_data: Dict, medication_data: Dict) -> str:
        """Calculate overall patient risk level"""
        risk_factors = []

        # Profile risk
        if profile_data.get("risk_level") == "Very High":
            risk_factors.append(3)
        elif profile_data.get("risk_level") == "High":
            risk_factors.append(2)
        elif profile_data.get("risk_level") == "Moderate":
            risk_factors.append(1)

        # History alerts
        history_alerts = history_data.get("clinical_alerts", [])
        high_severity_alerts = [alert for alert in history_alerts
                              if alert.get("severity") == "High"]
        if high_severity_alerts:
            risk_factors.append(2)
        elif history_alerts:
            risk_factors.append(1)

        # Critical imaging findings
        critical_findings = imaging_data.get("critical_findings", [])
        if critical_findings:
            risk_factors.append(3)

        # Medication safety alerts
        safety_alerts = medication_data.get("safety_alerts", [])
        critical_med_alerts = [alert for alert in safety_alerts
                             if alert.get("severity") == "Critical"]
        if critical_med_alerts:
            risk_factors.append(2)

        # Calculate overall risk
        total_risk = sum(risk_factors)
        if total_risk >= 6:
            return "Critical"
        elif total_risk >= 4:
            return "High"
        elif total_risk >= 2:
            return "Moderate"
        else:
            return "Low"

    def extract_key_findings(self, profile_data: Dict, history_data: Dict,
                           imaging_data: Dict, medication_data: Dict) -> List[str]:
        """Extract key findings from all agents"""
        findings = []

        # Profile findings
        if profile_data.get("risk_level") in ["High", "Very High"]:
            findings.append(f"High demographic risk profile ({profile_data.get('risk_level')})")

        # History findings
        for alert in history_data.get("clinical_alerts", []):
            if alert.get("severity") in ["High", "Critical"]:
                findings.append(f"Clinical alert: {alert.get('type')}")

        # Imaging findings
        for finding in imaging_data.get("critical_findings", []):
            findings.append(f"Critical imaging: {finding.get('study_type')} - {finding.get('impression')}")

        # Medication findings
        interactions = medication_data.get("interaction_analysis", {})
        if interactions.get("major_interactions"):
            findings.append(f"Major drug interactions identified ({len(interactions['major_interactions'])})")

        return findings[:5]  # Limit to top 5 findings

    def determine_immediate_actions(self, profile_data: Dict, history_data: Dict,
                                  imaging_data: Dict, medication_data: Dict) -> List[str]:
        """Determine immediate actions needed"""
        actions = []

        # Critical imaging findings
        for finding in imaging_data.get("critical_findings", []):
            actions.append(f"URGENT: Review {finding.get('study_type')} findings")

        # High severity alerts
        for alert in history_data.get("clinical_alerts", []):
            if alert.get("severity") == "High":
                actions.append(f"Address elevated {alert.get('type')}")

        # Critical medication alerts
        for alert in medication_data.get("safety_alerts", []):
            if alert.get("severity") == "Critical":
                actions.append(f"Medication review: {alert.get('medication')}")

        # Major drug interactions
        interactions = medication_data.get("interaction_analysis", {})
        if interactions.get("major_interactions"):
            actions.append("Review major drug interactions")

        return actions[:3]  # Limit to top 3 actions

    def generate_care_plan(self, profile_data: Dict, history_data: Dict,
                         imaging_data: Dict, medication_data: Dict) -> List[str]:
        """Generate care plan recommendations"""
        care_plan = []

        # Profile recommendations
        profile_recommendations = profile_data.get("recommendations", [])
        care_plan.extend(profile_recommendations[:2])

        # Follow-up imaging
        imaging_followup = imaging_data.get("follow_up_recommendations", [])
        for followup in imaging_followup[:2]:
            care_plan.append(f"Schedule {followup.get('type')}")

        # Medication recommendations
        med_recommendations = medication_data.get("recommendations", [])
        care_plan.extend(med_recommendations[:2])

        # Immunization needs
        immunization_status = history_data.get("immunization_status", {})
        for vaccine in immunization_status.get("due_vaccines", []):
            care_plan.append(f"Administer {vaccine} vaccine")

        return list(set(care_plan))[:6]  # Remove duplicates and limit

    def determine_priority_level(self, summary: Dict[str, Any]) -> str:
        """Determine patient priority level"""
        if summary["overall_risk_level"] == "Critical":
            return "URGENT"
        elif summary["immediate_actions"]:
            return "High Priority"
        elif summary["overall_risk_level"] == "High":
            return "Moderate Priority"
        else:
            return "Routine"

    def generate_summary_statistics(self, consolidated_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary statistics across all patients"""
        stats = {
            "total_patients": len(consolidated_data),
            "risk_distribution": {"Critical": 0, "High": 0, "Moderate": 0, "Low": 0},
            "priority_distribution": {"URGENT": 0, "High Priority": 0, "Moderate Priority": 0, "Routine": 0},
            "patients_with_immediate_actions": 0,
            "average_findings_per_patient": 0
        }

        total_findings = 0

        for patient_data in consolidated_data.values():
            # Risk distribution
            risk_level = patient_data.get("overall_risk_level", "Low")
            if risk_level in stats["risk_distribution"]:
                stats["risk_distribution"][risk_level] += 1

            # Priority distribution
            priority_level = patient_data.get("priority_level", "Routine")
            if priority_level in stats["priority_distribution"]:
                stats["priority_distribution"][priority_level] += 1

            # Immediate actions
            if patient_data.get("immediate_actions"):
                stats["patients_with_immediate_actions"] += 1

            # Key findings
            total_findings += len(patient_data.get("key_findings", []))

        # Calculate average
        if stats["total_patients"] > 0:
            stats["average_findings_per_patient"] = round(total_findings / stats["total_patients"], 1)

        return stats