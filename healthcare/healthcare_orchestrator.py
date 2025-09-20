#!/usr/bin/env python3
"""
Healthcare Workflow Orchestrator - Manages the 7-agent system
"""

import time
import logging
from typing import Dict, Any, List
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from pathlib import Path

# Import all healthcare agents
from agents import (
    ProfileAnalysisAgent,
    HistoryAnalysisAgent,
    MedicalImagingAgent,
    MedicationReviewAgent,
    DataConsolidationAgent,
    StaffAvailabilityAgent,
    VisitSummaryAgent
)

class HealthcareOrchestrator(QObject):
    """Orchestrates the healthcare agent workflow"""

    # Signals for UI updates
    workflow_started = pyqtSignal()
    workflow_completed = pyqtSignal(dict)
    agent_status_update = pyqtSignal(str, str)  # agent_name, status
    agent_progress_update = pyqtSignal(str, int)  # agent_name, progress
    agent_completed = pyqtSignal(str, dict)  # agent_name, result
    workflow_error = pyqtSignal(str)  # error_message

    def __init__(self, data_path: str):
        super().__init__()
        self.data_path = Path(data_path)
        self.agents = {}
        self.agent_results = {}
        self.workflow_state = "idle"  # idle, running, completed, error

        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger("HealthcareOrchestrator")

        # Initialize agents
        self.initialize_agents()

    def initialize_agents(self):
        """Initialize all healthcare agents"""
        try:
            # Phase 1: Parallel data analysis agents
            self.agents["profile"] = ProfileAnalysisAgent(str(self.data_path))
            self.agents["history"] = HistoryAnalysisAgent(str(self.data_path))
            self.agents["imaging"] = MedicalImagingAgent(str(self.data_path))
            self.agents["medication"] = MedicationReviewAgent(str(self.data_path))

            # Phase 2: Consolidation agent
            self.agents["consolidation"] = DataConsolidationAgent(str(self.data_path))

            # Phase 3: Staff and summary agents
            self.agents["staff"] = StaffAvailabilityAgent(str(self.data_path))
            self.agents["summary"] = VisitSummaryAgent(str(self.data_path))

            # Connect agent signals
            for agent_name, agent in self.agents.items():
                agent.status_update.connect(self.on_agent_status_update)
                agent.progress_update.connect(self.on_agent_progress_update)
                agent.result_ready.connect(self.on_agent_completed)
                agent.error_occurred.connect(self.on_agent_error)

            self.logger.info("Healthcare agents initialized successfully")

        except Exception as e:
            self.logger.error(f"Failed to initialize agents: {e}")
            self.workflow_error.emit(f"Agent initialization failed: {e}")

    def start_workflow(self):
        """Start the healthcare workflow"""
        if self.workflow_state == "running":
            self.logger.warning("Workflow already running")
            return

        try:
            self.workflow_state = "running"
            self.agent_results = {}
            self.workflow_started.emit()

            self.logger.info("Starting healthcare workflow - Night Automation Process")

            # Start Phase 1: Parallel analysis agents
            self.start_phase1_agents()

        except Exception as e:
            self.logger.error(f"Failed to start workflow: {e}")
            self.workflow_error.emit(f"Workflow start failed: {e}")
            self.workflow_state = "error"

    def start_phase1_agents(self):
        """Start Phase 1: Parallel data analysis agents"""
        self.logger.info("Phase 1: Starting parallel data analysis agents")

        # Start all Phase 1 agents in parallel
        phase1_agents = ["profile", "history", "imaging", "medication"]

        for agent_name in phase1_agents:
            if agent_name in self.agents:
                self.logger.info(f"Starting {agent_name} agent")
                self.agents[agent_name].start()

    def check_phase1_completion(self):
        """Check if Phase 1 is complete and start Phase 2"""
        phase1_agents = ["profile", "history", "imaging", "medication"]
        completed_agents = [name for name in phase1_agents if name in self.agent_results]

        if len(completed_agents) == len(phase1_agents):
            self.logger.info("Phase 1 completed. Starting Phase 2: Data Consolidation")
            self.start_phase2_consolidation()

    def start_phase2_consolidation(self):
        """Start Phase 2: Data consolidation"""
        try:
            # Pass results from Phase 1 to consolidation agent
            self.agents["consolidation"].set_agent_results(self.agent_results)
            self.agents["consolidation"].start()

        except Exception as e:
            self.logger.error(f"Failed to start Phase 2: {e}")
            self.workflow_error.emit(f"Phase 2 failed: {e}")

    def start_phase3_final(self):
        """Start Phase 3: Staff availability and visit summary"""
        try:
            self.logger.info("Phase 3: Starting staff and summary agents")

            # Start staff availability agent
            self.agents["staff"].start()

            # Wait briefly for staff agent, then start summary agent
            QTimer.singleShot(1000, self.start_summary_agent)

        except Exception as e:
            self.logger.error(f"Failed to start Phase 3: {e}")
            self.workflow_error.emit(f"Phase 3 failed: {e}")

    def start_summary_agent(self):
        """Start the visit summary agent with consolidated data"""
        try:
            if "consolidation" in self.agent_results:
                consolidated_data = self.agent_results["consolidation"]
                self.agents["summary"].set_consolidated_data(consolidated_data)
                self.agents["summary"].start()

        except Exception as e:
            self.logger.error(f"Failed to start summary agent: {e}")

    def on_agent_status_update(self, agent_name: str, status: str):
        """Handle agent status updates"""
        self.logger.info(f"Agent {agent_name}: {status}")
        self.agent_status_update.emit(agent_name, status)

    def on_agent_progress_update(self, agent_name: str, progress: int):
        """Handle agent progress updates"""
        self.agent_progress_update.emit(agent_name, progress)

    def on_agent_completed(self, agent_name: str, result: Dict[str, Any]):
        """Handle agent completion"""
        self.logger.info(f"Agent {agent_name} completed successfully")
        self.agent_results[agent_name] = result
        self.agent_completed.emit(agent_name, result)

        # Check workflow progression
        if agent_name in ["profile", "history", "imaging", "medication"]:
            self.check_phase1_completion()
        elif agent_name == "consolidation":
            self.start_phase3_final()
        elif agent_name in ["staff", "summary"]:
            self.check_workflow_completion()

    def check_workflow_completion(self):
        """Check if entire workflow is complete"""
        required_agents = ["profile", "history", "imaging", "medication",
                          "consolidation", "staff", "summary"]
        completed_agents = list(self.agent_results.keys())

        if all(agent in completed_agents for agent in required_agents):
            self.logger.info("Healthcare workflow completed successfully")
            self.workflow_state = "completed"
            self.workflow_completed.emit(self.agent_results)

    def on_agent_error(self, agent_name: str, error_message: str):
        """Handle agent errors"""
        self.logger.error(f"Agent {agent_name} error: {error_message}")
        self.workflow_error.emit(f"Agent {agent_name} failed: {error_message}")
        self.workflow_state = "error"

    def stop_workflow(self):
        """Stop the workflow and all agents"""
        self.logger.info("Stopping healthcare workflow")
        self.workflow_state = "idle"

        for agent in self.agents.values():
            if agent.isRunning():
                agent.stop()

    def get_workflow_status(self) -> Dict[str, Any]:
        """Get current workflow status"""
        agent_statuses = {}
        for name, agent in self.agents.items():
            agent_statuses[name] = {
                "running": agent.isRunning(),
                "completed": name in self.agent_results
            }

        return {
            "workflow_state": self.workflow_state,
            "agents": agent_statuses,
            "completed_count": len(self.agent_results),
            "total_agents": len(self.agents)
        }

    def get_results_summary(self) -> Dict[str, Any]:
        """Get summary of all agent results"""
        if not self.agent_results:
            return {"status": "No results available"}

        summary = {
            "workflow_completed": self.workflow_state == "completed",
            "total_agents": len(self.agents),
            "completed_agents": len(self.agent_results),
            "results_available": list(self.agent_results.keys())
        }

        # Add consolidated results if available
        if "consolidation" in self.agent_results:
            consolidated = self.agent_results["consolidation"]
            if "summary_statistics" in consolidated:
                summary["patient_statistics"] = consolidated["summary_statistics"]

        return summary

    def get_patient_results(self, patient_id: str) -> Dict[str, Any]:
        """Get results for a specific patient"""
        patient_results = {}

        for agent_name, result in self.agent_results.items():
            if isinstance(result, dict):
                # Look for patient data in various result structures
                for key, value in result.items():
                    if isinstance(value, dict) and patient_id in value:
                        patient_results[agent_name] = value[patient_id]

        return patient_results

    def export_results(self, export_path: str) -> bool:
        """Export all results to specified path"""
        try:
            import json
            export_file = Path(export_path) / f"healthcare_results_{int(time.time())}.json"

            export_data = {
                "workflow_info": {
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "status": self.workflow_state,
                    "data_path": str(self.data_path)
                },
                "agent_results": self.agent_results,
                "summary": self.get_results_summary()
            }

            with open(export_file, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)

            self.logger.info(f"Results exported to {export_file}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to export results: {e}")
            return False