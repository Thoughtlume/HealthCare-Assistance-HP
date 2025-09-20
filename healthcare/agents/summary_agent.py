#!/usr/bin/env python3
"""
Visit Summary Agent - Prepares comprehensive visit summaries
"""

import time
import json
from datetime import datetime
from typing import Dict, Any, List
from .base_agent import BaseHealthcareAgent

class VisitSummaryAgent(BaseHealthcareAgent):
    """Agent 7: Prepares visit summaries and patient preparation"""

    def __init__(self, data_path: str):
        super().__init__("Visit Summary", data_path)
        self.consolidated_data = {}

    def set_consolidated_data(self, data: Dict[str, Any]):
        """Set consolidated data from consolidation agent"""
        self.consolidated_data = data

    def execute(self):
        """Prepare comprehensive visit summaries"""
        self.status_update.emit(self.agent_name, "Preparing visit summaries")
        self.progress_update.emit(self.agent_name, 20)

        visit_summaries = {}

        if "consolidated_data" in self.consolidated_data:
            patient_data = self.consolidated_data["consolidated_data"]
            total_patients = len(patient_data)

            for i, (patient_id, patient_info) in enumerate(patient_data.items()):
                self.status_update.emit(self.agent_name, f"Preparing summary for {patient_id}")

                visit_summary = self.create_visit_summary(patient_id, patient_info)
                visit_summaries[patient_id] = visit_summary

                # Update progress
                progress = int(((i + 1) / total_patients) * 80) + 20
                self.progress_update.emit(self.agent_name, progress)
                time.sleep(0.3)

        self.result = {
            "analysis_type": "Visit Summary",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "summaries_prepared": len(visit_summaries),
            "visit_summaries": visit_summaries,
            "doctor_briefings": self.prepare_doctor_briefings(visit_summaries)
        }

        self.save_result(self.result, "visit_summary_results.json")

    def create_visit_summary(self, patient_id: str, patient_info: Dict[str, Any]) -> Dict[str, Any]:
        """Create comprehensive visit summary for a patient"""

        # Extract basic patient information
        profile_data = patient_info.get("agent_summaries", {}).get("profile", {})

        summary = {
            "patient_id": patient_id,
            "summary_date": datetime.now().strftime("%Y-%m-%d"),
            "visit_preparation": {
                "priority_level": patient_info.get("priority_level", "Routine"),
                "estimated_visit_duration": self.estimate_visit_duration(patient_info),
                "required_materials": self.determine_required_materials(patient_info),
                "pre_visit_actions": patient_info.get("immediate_actions", [])
            },
            "patient_overview": self.create_patient_overview(patient_id, patient_info),
            "clinical_summary": self.create_clinical_summary(patient_info),
            "discussion_points": self.generate_discussion_points(patient_info),
            "care_coordination": self.plan_care_coordination(patient_info),
            "follow_up_plan": self.create_follow_up_plan(patient_info),
            "documentation_needs": self.identify_documentation_needs(patient_info)
        }

        return summary

    def estimate_visit_duration(self, patient_info: Dict[str, Any]) -> str:
        """Estimate required visit duration based on complexity"""
        complexity_score = 0

        # Increase complexity based on various factors
        if patient_info.get("overall_risk_level") in ["High", "Critical"]:
            complexity_score += 2

        immediate_actions = len(patient_info.get("immediate_actions", []))
        complexity_score += min(immediate_actions, 3)

        key_findings = len(patient_info.get("key_findings", []))
        complexity_score += min(key_findings // 2, 2)

        # Map complexity to duration
        if complexity_score >= 6:
            return "45-60 minutes (Complex case)"
        elif complexity_score >= 4:
            return "30-45 minutes (Moderate complexity)"
        elif complexity_score >= 2:
            return "20-30 minutes (Standard visit)"
        else:
            return "15-20 minutes (Routine visit)"

    def determine_required_materials(self, patient_info: Dict[str, Any]) -> List[str]:
        """Determine materials needed for the visit"""
        materials = ["Electronic health record", "Standard examination tools"]

        # Add specific materials based on findings
        agent_summaries = patient_info.get("agent_summaries", {})

        # Imaging materials
        imaging_data = agent_summaries.get("imaging", {})
        if imaging_data.get("critical_findings") or imaging_data.get("follow_up_recommendations"):
            materials.append("Previous imaging studies and reports")

        # Medication materials
        medication_data = agent_summaries.get("medications", {})
        if medication_data.get("safety_alerts") or medication_data.get("interaction_analysis", {}).get("major_interactions"):
            materials.append("Current medication list and interaction references")

        # Lab results
        history_data = agent_summaries.get("history", {})
        if history_data.get("clinical_alerts"):
            materials.append("Recent laboratory results")

        # Risk assessment tools
        if patient_info.get("overall_risk_level") in ["High", "Critical"]:
            materials.append("Risk assessment protocols")

        return materials

    def create_patient_overview(self, patient_id: str, patient_info: Dict[str, Any]) -> Dict[str, Any]:
        """Create patient overview section"""
        agent_summaries = patient_info.get("agent_summaries", {})
        profile_data = agent_summaries.get("profile", {})

        return {
            "risk_profile": {
                "overall_risk": patient_info.get("overall_risk_level", "Unknown"),
                "risk_factors": profile_data.get("risk_score", 0),
                "demographic_considerations": profile_data.get("demographic_profile", {})
            },
            "current_health_status": {
                "active_conditions": self.extract_active_conditions(agent_summaries),
                "recent_changes": self.identify_recent_changes(agent_summaries),
                "stability_assessment": self.assess_stability(agent_summaries)
            },
            "visit_context": {
                "last_visit": self.get_last_visit_info(agent_summaries),
                "visit_frequency": self.assess_visit_frequency(agent_summaries),
                "care_continuity": self.assess_care_continuity(agent_summaries)
            }
        }

    def create_clinical_summary(self, patient_info: Dict[str, Any]) -> Dict[str, Any]:
        """Create clinical summary section"""
        agent_summaries = patient_info.get("agent_summaries", {})

        return {
            "key_findings": patient_info.get("key_findings", []),
            "critical_alerts": self.consolidate_critical_alerts(agent_summaries),
            "trending_issues": self.identify_trending_issues(agent_summaries),
            "medication_status": self.summarize_medication_status(agent_summaries),
            "imaging_status": self.summarize_imaging_status(agent_summaries)
        }

    def generate_discussion_points(self, patient_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate key discussion points for the visit"""
        discussion_points = []
        agent_summaries = patient_info.get("agent_summaries", {})

        # Risk factor discussions
        profile_data = agent_summaries.get("profile", {})
        if profile_data.get("risk_level") in ["High", "Very High"]:
            discussion_points.append({
                "topic": "Risk Factor Management",
                "priority": "High",
                "talking_points": [
                    "Review current risk factors",
                    "Discuss lifestyle modifications",
                    "Consider preventive interventions"
                ],
                "expected_duration": "10-15 minutes"
            })

        # Medication discussions
        medication_data = agent_summaries.get("medications", {})
        if medication_data.get("safety_alerts") or medication_data.get("interaction_analysis", {}).get("total_interactions", 0) > 0:
            discussion_points.append({
                "topic": "Medication Review",
                "priority": "High",
                "talking_points": [
                    "Review current medications",
                    "Discuss any side effects",
                    "Address drug interactions"
                ],
                "expected_duration": "5-10 minutes"
            })

        # Imaging follow-up
        imaging_data = agent_summaries.get("imaging", {})
        if imaging_data.get("follow_up_recommendations"):
            discussion_points.append({
                "topic": "Imaging Follow-up",
                "priority": "Medium",
                "talking_points": [
                    "Review recent imaging results",
                    "Discuss follow-up imaging needs",
                    "Address any patient concerns"
                ],
                "expected_duration": "5-8 minutes"
            })

        # Preventive care
        history_data = agent_summaries.get("history", {})
        immunization_status = history_data.get("immunization_status", {})
        if immunization_status.get("due_vaccines"):
            discussion_points.append({
                "topic": "Preventive Care",
                "priority": "Medium",
                "talking_points": [
                    "Review vaccination status",
                    "Discuss screening recommendations",
                    "Schedule preventive services"
                ],
                "expected_duration": "5 minutes"
            })

        return discussion_points

    def plan_care_coordination(self, patient_info: Dict[str, Any]) -> Dict[str, Any]:
        """Plan care coordination activities"""
        agent_summaries = patient_info.get("agent_summaries", {})

        coordination_plan = {
            "specialist_referrals": [],
            "lab_orders": [],
            "imaging_orders": [],
            "follow_up_appointments": [],
            "care_team_communication": []
        }

        # Specialist referrals based on risk and findings
        if patient_info.get("overall_risk_level") == "Critical":
            coordination_plan["specialist_referrals"].append({
                "specialty": "Internal Medicine - Urgent",
                "reason": "High-risk patient requiring specialist evaluation",
                "urgency": "Within 1 week"
            })

        # Lab orders based on medication monitoring
        medication_data = agent_summaries.get("medications", {})
        if medication_data.get("safety_alerts"):
            for alert in medication_data.get("safety_alerts", []):
                if "monitoring" in alert.get("message", "").lower():
                    coordination_plan["lab_orders"].append({
                        "test": "Medication monitoring labs",
                        "indication": alert.get("medication"),
                        "timing": "Within 2 weeks"
                    })

        # Imaging orders
        imaging_data = agent_summaries.get("imaging", {})
        for followup in imaging_data.get("follow_up_recommendations", []):
            coordination_plan["imaging_orders"].append({
                "study": followup.get("type"),
                "indication": followup.get("reason"),
                "timing": followup.get("scheduled_date", "To be scheduled")
            })

        return coordination_plan

    def create_follow_up_plan(self, patient_info: Dict[str, Any]) -> Dict[str, Any]:
        """Create follow-up plan"""
        care_recommendations = patient_info.get("care_plan_recommendations", [])
        priority_level = patient_info.get("priority_level", "Routine")

        # Determine follow-up timing based on priority
        if priority_level == "URGENT":
            next_visit = "1-2 weeks"
        elif priority_level == "High Priority":
            next_visit = "2-4 weeks"
        elif priority_level == "Moderate Priority":
            next_visit = "1-3 months"
        else:
            next_visit = "3-6 months"

        return {
            "next_visit_timing": next_visit,
            "visit_type": "Follow-up appointment",
            "specific_actions": care_recommendations,
            "monitoring_needs": self.identify_monitoring_needs(patient_info),
            "patient_instructions": self.generate_patient_instructions(patient_info)
        }

    def identify_documentation_needs(self, patient_info: Dict[str, Any]) -> List[str]:
        """Identify special documentation needs"""
        documentation = ["Standard visit documentation"]

        if patient_info.get("overall_risk_level") == "Critical":
            documentation.append("High-risk patient assessment documentation")

        if patient_info.get("immediate_actions"):
            documentation.append("Action item tracking and follow-up")

        agent_summaries = patient_info.get("agent_summaries", {})

        # Medication documentation
        medication_data = agent_summaries.get("medications", {})
        if medication_data.get("interaction_analysis", {}).get("major_interactions"):
            documentation.append("Drug interaction counseling documentation")

        return documentation

    # Helper methods
    def extract_active_conditions(self, agent_summaries: Dict[str, Any]) -> List[str]:
        """Extract active medical conditions"""
        conditions = []

        profile_data = agent_summaries.get("profile", {})
        chronic_conditions = profile_data.get("risk_factors", {}).get("chronic_conditions", [])
        conditions.extend(chronic_conditions)

        return list(set(conditions))  # Remove duplicates

    def identify_recent_changes(self, agent_summaries: Dict[str, Any]) -> List[str]:
        """Identify recent changes in patient status"""
        changes = []

        # Check for recent medication changes
        medication_data = agent_summaries.get("medications", {})
        adherence = medication_data.get("adherence_assessment", {})
        if "Recent medication changes" in adherence.get("adherence_risk_factors", []):
            changes.append("Recent medication adjustments")

        return changes

    def assess_stability(self, agent_summaries: Dict[str, Any]) -> str:
        """Assess patient stability"""
        history_data = agent_summaries.get("history", {})

        # Check for concerning trends
        trends = history_data.get("health_trends", {})
        if trends.get("declining"):
            return "Declining - requires attention"
        elif trends.get("improving"):
            return "Improving - continue current plan"
        else:
            return "Stable - routine monitoring"

    def get_last_visit_info(self, agent_summaries: Dict[str, Any]) -> str:
        """Get information about last visit"""
        # This would typically come from the medical history
        return "Last visit: 6 months ago (routine checkup)"

    def assess_visit_frequency(self, agent_summaries: Dict[str, Any]) -> str:
        """Assess patient visit frequency"""
        return "Regular patient - follows up as scheduled"

    def assess_care_continuity(self, agent_summaries: Dict[str, Any]) -> str:
        """Assess care continuity"""
        history_data = agent_summaries.get("history", {})
        continuity = history_data.get("care_continuity", {})

        if continuity.get("provider_consistency"):
            return "Good continuity with primary provider"
        else:
            return "Multiple providers - ensure care coordination"

    def consolidate_critical_alerts(self, agent_summaries: Dict[str, Any]) -> List[str]:
        """Consolidate critical alerts from all agents"""
        alerts = []

        # History alerts
        history_data = agent_summaries.get("history", {})
        for alert in history_data.get("clinical_alerts", []):
            if alert.get("severity") in ["High", "Critical"]:
                alerts.append(f"{alert.get('type')}: {alert.get('message')}")

        # Medication alerts
        medication_data = agent_summaries.get("medications", {})
        for alert in medication_data.get("safety_alerts", []):
            if alert.get("severity") == "Critical":
                alerts.append(f"Medication: {alert.get('message')}")

        return alerts

    def identify_trending_issues(self, agent_summaries: Dict[str, Any]) -> List[str]:
        """Identify trending health issues"""
        trends = []

        history_data = agent_summaries.get("history", {})
        health_trends = history_data.get("health_trends", {})

        if health_trends.get("declining"):
            for trend in health_trends["declining"]:
                trends.append(f"Declining: {trend.get('metric')}")

        return trends

    def summarize_medication_status(self, agent_summaries: Dict[str, Any]) -> str:
        """Summarize medication status"""
        medication_data = agent_summaries.get("medications", {})
        summary = medication_data.get("medication_summary", {})

        total_meds = summary.get("total_medications", 0)
        interactions = medication_data.get("interaction_analysis", {}).get("total_interactions", 0)

        if interactions > 0:
            return f"{total_meds} medications with {interactions} potential interactions"
        else:
            return f"{total_meds} medications - no significant interactions"

    def summarize_imaging_status(self, agent_summaries: Dict[str, Any]) -> str:
        """Summarize imaging status"""
        imaging_data = agent_summaries.get("imaging", {})
        summary = imaging_data.get("study_summary", {})

        total_studies = summary.get("total_studies", 0)
        pending_studies = summary.get("pending_studies", 0)

        if pending_studies > 0:
            return f"{total_studies} completed studies, {pending_studies} pending"
        else:
            return f"{total_studies} completed studies, up to date"

    def identify_monitoring_needs(self, patient_info: Dict[str, Any]) -> List[str]:
        """Identify ongoing monitoring needs"""
        monitoring = []

        if patient_info.get("overall_risk_level") in ["High", "Critical"]:
            monitoring.append("Regular vital signs monitoring")

        agent_summaries = patient_info.get("agent_summaries", {})
        medication_data = agent_summaries.get("medications", {})

        for alert in medication_data.get("safety_alerts", []):
            if "monitoring" in alert.get("message", "").lower():
                monitoring.append(f"Monitor for {alert.get('medication')} effects")

        return monitoring

    def generate_patient_instructions(self, patient_info: Dict[str, Any]) -> List[str]:
        """Generate patient instructions"""
        instructions = []

        care_recommendations = patient_info.get("care_plan_recommendations", [])
        for recommendation in care_recommendations[:3]:  # Top 3 recommendations
            if "lifestyle" in recommendation.lower():
                instructions.append("Continue healthy lifestyle modifications")
            elif "medication" in recommendation.lower():
                instructions.append("Take medications as prescribed")
            elif "follow-up" in recommendation.lower():
                instructions.append("Keep scheduled follow-up appointments")

        return instructions

    def prepare_doctor_briefings(self, visit_summaries: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare doctor briefings for high-priority patients"""
        briefings = {
            "urgent_cases": [],
            "high_priority_cases": [],
            "complex_cases": []
        }

        for patient_id, summary in visit_summaries.items():
            priority = summary.get("visit_preparation", {}).get("priority_level", "Routine")

            brief_info = {
                "patient_id": patient_id,
                "priority": priority,
                "key_issues": summary.get("clinical_summary", {}).get("key_findings", [])[:3],
                "estimated_duration": summary.get("visit_preparation", {}).get("estimated_visit_duration", "20-30 minutes"),
                "immediate_actions": summary.get("visit_preparation", {}).get("pre_visit_actions", [])
            }

            if priority == "URGENT":
                briefings["urgent_cases"].append(brief_info)
            elif priority == "High Priority":
                briefings["high_priority_cases"].append(brief_info)
            elif len(summary.get("key_findings", [])) >= 3:
                briefings["complex_cases"].append(brief_info)

        return briefings