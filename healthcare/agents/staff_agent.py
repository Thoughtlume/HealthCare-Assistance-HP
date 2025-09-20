#!/usr/bin/env python3
"""
Staff Availability Agent - Checks staff schedules and availability
"""

import time
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List
from .base_agent import BaseHealthcareAgent

class StaffAvailabilityAgent(BaseHealthcareAgent):
    """Agent 6: Checks staff availability for patient scheduling"""

    def __init__(self, data_path: str):
        super().__init__("Staff Availability", data_path)
        self.staff_schedules = self.load_staff_schedules()

    def execute(self):
        """Check staff availability and generate scheduling recommendations"""
        self.status_update.emit(self.agent_name, "Checking staff schedules")
        self.progress_update.emit(self.agent_name, 20)

        # Check availability for next 7 days
        availability_analysis = self.analyze_availability()

        self.progress_update.emit(self.agent_name, 60)
        self.status_update.emit(self.agent_name, "Generating scheduling recommendations")

        # Generate scheduling recommendations
        scheduling_recommendations = self.generate_scheduling_recommendations()

        self.progress_update.emit(self.agent_name, 90)

        self.result = {
            "analysis_type": "Staff Availability",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "availability_period": "Next 7 days",
            "staff_availability": availability_analysis,
            "scheduling_recommendations": scheduling_recommendations,
            "optimal_slots": self.find_optimal_time_slots()
        }

        self.save_result(self.result, "staff_availability_results.json")

    def load_staff_schedules(self) -> Dict[str, Any]:
        """Load staff schedule data (simulated)"""
        return {
            "physicians": {
                "Dr. Emily Wilson": {
                    "specialty": "Internal Medicine",
                    "availability": {
                        "monday": ["09:00-12:00", "14:00-17:00"],
                        "tuesday": ["09:00-12:00", "14:00-17:00"],
                        "wednesday": ["09:00-12:00"],
                        "thursday": ["09:00-12:00", "14:00-17:00"],
                        "friday": ["09:00-12:00", "14:00-16:00"]
                    },
                    "current_bookings": 15,
                    "max_daily_patients": 20
                },
                "Dr. Lisa Rodriguez": {
                    "specialty": "Family Medicine",
                    "availability": {
                        "monday": ["08:00-12:00", "13:00-17:00"],
                        "tuesday": ["08:00-12:00", "13:00-17:00"],
                        "wednesday": ["08:00-12:00", "13:00-17:00"],
                        "thursday": ["08:00-12:00"],
                        "friday": ["08:00-12:00", "13:00-16:00"]
                    },
                    "current_bookings": 18,
                    "max_daily_patients": 25
                },
                "Dr. Michael Chen": {
                    "specialty": "Emergency Medicine",
                    "availability": {
                        "monday": ["06:00-18:00"],
                        "tuesday": ["06:00-18:00"],
                        "wednesday": ["18:00-06:00"],  # Night shift
                        "thursday": ["18:00-06:00"],   # Night shift
                        "friday": ["06:00-18:00"]
                    },
                    "current_bookings": 8,
                    "max_daily_patients": 15
                }
            },
            "specialists": {
                "Dr. James Park": {
                    "specialty": "Radiology",
                    "availability": {
                        "monday": ["07:00-19:00"],
                        "tuesday": ["07:00-19:00"],
                        "wednesday": ["07:00-19:00"],
                        "thursday": ["07:00-19:00"],
                        "friday": ["07:00-17:00"]
                    },
                    "current_bookings": 12,
                    "max_daily_patients": 30
                },
                "Dr. Sarah Kim": {
                    "specialty": "Cardiology",
                    "availability": {
                        "monday": ["09:00-17:00"],
                        "tuesday": ["09:00-17:00"],
                        "wednesday": ["09:00-17:00"],
                        "thursday": ["09:00-17:00"],
                        "friday": ["09:00-16:00"]
                    },
                    "current_bookings": 10,
                    "max_daily_patients": 12
                }
            },
            "nursing_staff": {
                "total_nurses": 15,
                "shift_coverage": {
                    "day_shift": {"nurses": 8, "hours": "07:00-19:00"},
                    "night_shift": {"nurses": 4, "hours": "19:00-07:00"},
                    "weekend": {"nurses": 6, "hours": "07:00-19:00"}
                }
            },
            "support_staff": {
                "lab_technicians": 4,
                "imaging_technicians": 3,
                "administrative": 6
            }
        }

    def analyze_availability(self) -> Dict[str, Any]:
        """Analyze staff availability for the next week"""
        current_date = datetime.now()
        availability = {
            "physicians": {},
            "specialists": {},
            "nursing_capacity": {},
            "overall_capacity": {}
        }

        # Analyze physician availability
        for doctor, info in self.staff_schedules["physicians"].items():
            availability["physicians"][doctor] = self.calculate_doctor_availability(doctor, info)

        # Analyze specialist availability
        for specialist, info in self.staff_schedules["specialists"].items():
            availability["specialists"][specialist] = self.calculate_doctor_availability(specialist, info)

        # Analyze nursing capacity
        availability["nursing_capacity"] = self.analyze_nursing_capacity()

        # Calculate overall capacity
        availability["overall_capacity"] = self.calculate_overall_capacity()

        return availability

    def calculate_doctor_availability(self, doctor_name: str, doctor_info: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate availability for a specific doctor"""
        current_bookings = doctor_info.get("current_bookings", 0)
        max_patients = doctor_info.get("max_daily_patients", 20)
        availability_slots = doctor_info.get("availability", {})

        available_slots = []
        total_hours = 0

        for day, time_slots in availability_slots.items():
            for time_slot in time_slots:
                start_time, end_time = time_slot.split("-")
                start_hour = int(start_time.split(":")[0])
                end_hour = int(end_time.split(":")[0])
                hours = end_hour - start_hour
                total_hours += hours

                available_slots.append({
                    "day": day,
                    "time_slot": time_slot,
                    "hours": hours,
                    "estimated_capacity": hours * 2  # 2 patients per hour
                })

        capacity_utilization = (current_bookings / max_patients) * 100 if max_patients > 0 else 0

        return {
            "specialty": doctor_info.get("specialty", "General"),
            "current_bookings": current_bookings,
            "max_daily_patients": max_patients,
            "available_capacity": max_patients - current_bookings,
            "capacity_utilization": round(capacity_utilization, 1),
            "total_weekly_hours": total_hours,
            "available_slots": available_slots,
            "status": "Available" if capacity_utilization < 90 else "Nearly Full" if capacity_utilization < 100 else "Fully Booked"
        }

    def analyze_nursing_capacity(self) -> Dict[str, Any]:
        """Analyze nursing staff capacity"""
        nursing_info = self.staff_schedules["nursing_staff"]
        shift_coverage = nursing_info.get("shift_coverage", {})

        return {
            "total_nurses": nursing_info.get("total_nurses", 0),
            "day_shift_capacity": shift_coverage.get("day_shift", {}).get("nurses", 0),
            "night_shift_capacity": shift_coverage.get("night_shift", {}).get("nurses", 0),
            "weekend_capacity": shift_coverage.get("weekend", {}).get("nurses", 0),
            "nurse_to_patient_ratio": "1:6",  # Standard ratio
            "capacity_status": "Adequate"
        }

    def calculate_overall_capacity(self) -> Dict[str, Any]:
        """Calculate overall facility capacity"""
        total_physicians = len(self.staff_schedules["physicians"])
        total_specialists = len(self.staff_schedules["specialists"])

        # Calculate total capacity
        total_daily_capacity = 0
        total_current_bookings = 0

        for doctor_info in self.staff_schedules["physicians"].values():
            total_daily_capacity += doctor_info.get("max_daily_patients", 0)
            total_current_bookings += doctor_info.get("current_bookings", 0)

        for specialist_info in self.staff_schedules["specialists"].values():
            total_daily_capacity += specialist_info.get("max_daily_patients", 0)
            total_current_bookings += specialist_info.get("current_bookings", 0)

        utilization_rate = (total_current_bookings / total_daily_capacity) * 100 if total_daily_capacity > 0 else 0

        return {
            "total_physicians": total_physicians,
            "total_specialists": total_specialists,
            "total_daily_capacity": total_daily_capacity,
            "current_bookings": total_current_bookings,
            "available_slots": total_daily_capacity - total_current_bookings,
            "utilization_rate": round(utilization_rate, 1),
            "capacity_status": self.get_capacity_status(utilization_rate)
        }

    def get_capacity_status(self, utilization_rate: float) -> str:
        """Get capacity status based on utilization rate"""
        if utilization_rate < 60:
            return "Low Demand"
        elif utilization_rate < 80:
            return "Moderate Demand"
        elif utilization_rate < 95:
            return "High Demand"
        else:
            return "At Capacity"

    def generate_scheduling_recommendations(self) -> List[Dict[str, Any]]:
        """Generate scheduling recommendations"""
        recommendations = []

        # Check for overbooked doctors
        for doctor, info in self.staff_schedules["physicians"].items():
            utilization = (info.get("current_bookings", 0) / info.get("max_daily_patients", 1)) * 100
            if utilization > 90:
                recommendations.append({
                    "type": "High Utilization Alert",
                    "doctor": doctor,
                    "message": f"{doctor} is at {utilization:.1f}% capacity",
                    "recommendation": "Consider redistributing patients or extending hours",
                    "priority": "High"
                })

        # Recommend optimal scheduling
        recommendations.append({
            "type": "Optimal Scheduling",
            "message": "Best availability found in morning slots",
            "recommendation": "Schedule non-urgent appointments between 9:00-11:00 AM",
            "priority": "Medium"
        })

        # Weekend coverage
        recommendations.append({
            "type": "Weekend Coverage",
            "message": "Limited weekend availability",
            "recommendation": "Schedule urgent cases for Friday afternoon or Monday morning",
            "priority": "Low"
        })

        return recommendations

    def find_optimal_time_slots(self) -> List[Dict[str, Any]]:
        """Find optimal time slots for scheduling"""
        optimal_slots = []

        # Morning slots (typically less busy)
        optimal_slots.append({
            "time_period": "Morning (9:00-11:00 AM)",
            "availability": "High",
            "recommended_for": ["Routine checkups", "Lab work", "Consultations"],
            "doctors_available": ["Dr. Emily Wilson", "Dr. Lisa Rodriguez"],
            "estimated_wait_time": "15-20 minutes"
        })

        # Early afternoon slots
        optimal_slots.append({
            "time_period": "Early Afternoon (2:00-3:00 PM)",
            "availability": "Moderate",
            "recommended_for": ["Follow-up visits", "Specialist consultations"],
            "doctors_available": ["Dr. Emily Wilson", "Dr. Sarah Kim"],
            "estimated_wait_time": "20-30 minutes"
        })

        # Late afternoon slots (often have cancellations)
        optimal_slots.append({
            "time_period": "Late Afternoon (4:00-5:00 PM)",
            "availability": "Variable",
            "recommended_for": ["Urgent appointments", "Walk-ins"],
            "doctors_available": ["Dr. Lisa Rodriguez"],
            "estimated_wait_time": "10-25 minutes"
        })

        return optimal_slots