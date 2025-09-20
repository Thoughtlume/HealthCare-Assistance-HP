#!/usr/bin/env python3
"""
Healthcare Dashboard UI - Main interface for the 7-agent system
"""

import sys
import os
from pathlib import Path
from typing import Dict, Any

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QPushButton, QProgressBar, QTextEdit,
    QScrollArea, QFrame, QGroupBox, QTabWidget, QTableWidget,
    QTableWidgetItem, QHeaderView, QSplitter, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QPalette, QColor, QPixmap, QIcon

# Import existing smooth components from main project
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from src.smooth_text_display import SmoothStreamingDisplay
from src.minimal_ui_components import MinimalButton, StatusDot

# Import healthcare orchestrator
from healthcare.healthcare_orchestrator import HealthcareOrchestrator

class AgentStatusWidget(QFrame):
    """Widget to display individual agent status"""

    def __init__(self, agent_name: str, display_name: str):
        super().__init__()
        self.agent_name = agent_name
        self.display_name = display_name
        self.setup_ui()

    def setup_ui(self):
        self.setFrameStyle(QFrame.Shape.Box)
        self.setStyleSheet("""
            QFrame {
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                background-color: #f8f9fa;
                margin: 5px;
                padding: 10px;
            }
        """)

        layout = QVBoxLayout(self)

        # Agent name and status dot
        header_layout = QHBoxLayout()
        self.status_dot = StatusDot()
        self.status_dot.set_status("idle")

        name_label = QLabel(self.display_name)
        name_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))

        header_layout.addWidget(self.status_dot)
        header_layout.addWidget(name_label)
        header_layout.addStretch()

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #ddd;
                border-radius: 5px;
                text-align: center;
                height: 20px;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 3px;
            }
        """)

        # Status text
        self.status_label = QLabel("Ready")
        self.status_label.setFont(QFont("Arial", 9))
        self.status_label.setStyleSheet("color: #666;")

        layout.addLayout(header_layout)
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.status_label)

    def update_status(self, status: str):
        """Update agent status"""
        self.status_label.setText(status)

        if status.lower() in ["starting", "running", "analyzing", "processing"]:
            self.status_dot.set_status("active")
        elif status.lower() in ["completed", "finished"]:
            self.status_dot.set_status("success")
            self.progress_bar.setValue(100)
        elif "error" in status.lower():
            self.status_dot.set_status("error")
        else:
            self.status_dot.set_status("idle")

    def update_progress(self, progress: int):
        """Update progress bar"""
        self.progress_bar.setValue(progress)

class PatientSummaryWidget(QWidget):
    """Widget to display patient summary information"""

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        # Title
        title = QLabel("Patient Analysis Summary")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Summary table
        self.summary_table = QTableWidget()
        self.summary_table.setColumnCount(4)
        self.summary_table.setHorizontalHeaderLabels([
            "Patient ID", "Risk Level", "Priority", "Key Findings"
        ])

        # Make table headers bold
        header = self.summary_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # Style the table
        self.summary_table.setStyleSheet("""
            QTableWidget {
                gridline-color: #e0e0e0;
                background-color: white;
                alternate-background-color: #f5f5f5;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #e0e0e0;
            }
            QHeaderView::section {
                background-color: #4CAF50;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)

        layout.addWidget(title)
        layout.addWidget(self.summary_table)

    def update_summary(self, consolidated_data: Dict[str, Any]):
        """Update patient summary with consolidated data"""
        if "consolidated_data" not in consolidated_data:
            return

        patients = consolidated_data["consolidated_data"]
        self.summary_table.setRowCount(len(patients))

        for row, (patient_id, data) in enumerate(patients.items()):
            # Patient ID
            self.summary_table.setItem(row, 0, QTableWidgetItem(patient_id))

            # Risk Level
            risk_level = data.get("overall_risk_level", "Unknown")
            risk_item = QTableWidgetItem(risk_level)

            # Color code risk levels
            if risk_level == "Critical":
                risk_item.setBackground(QColor("#ffebee"))
            elif risk_level == "High":
                risk_item.setBackground(QColor("#fff3e0"))
            elif risk_level == "Moderate":
                risk_item.setBackground(QColor("#f3e5f5"))
            else:
                risk_item.setBackground(QColor("#e8f5e8"))

            self.summary_table.setItem(row, 1, risk_item)

            # Priority
            priority = data.get("priority_level", "Routine")
            self.summary_table.setItem(row, 2, QTableWidgetItem(priority))

            # Key Findings (first 2)
            findings = data.get("key_findings", [])
            findings_text = "; ".join(findings[:2]) if findings else "None"
            if len(findings_text) > 80:
                findings_text = findings_text[:77] + "..."

            self.summary_table.setItem(row, 3, QTableWidgetItem(findings_text))

class HealthcareDashboard(QMainWindow):
    """Main healthcare dashboard window"""

    def __init__(self):
        super().__init__()
        self.orchestrator = None
        self.setup_ui()
        self.setup_orchestrator()

    def setup_ui(self):
        self.setWindowTitle("Healthcare AI Agent Dashboard - HP High-End PC POC")
        self.setGeometry(100, 100, 1400, 900)

        # Set application style
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QVBoxLayout(central_widget)

        # Header
        self.create_header(main_layout)

        # Main content splitter
        splitter = QSplitter(Qt.Orientation.Vertical)

        # Agent status section
        self.create_agent_status_section(splitter)

        # Results section
        self.create_results_section(splitter)

        splitter.setSizes([400, 500])
        main_layout.addWidget(splitter)

        # Control buttons
        self.create_control_buttons(main_layout)

    def create_header(self, layout):
        """Create header section"""
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                color: white;
                border-radius: 10px;
                padding: 15px;
            }
        """)

        header_layout = QHBoxLayout(header_frame)

        # Title
        title = QLabel("Healthcare AI Agent System")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")

        # Status indicator
        self.main_status = QLabel("System Ready")
        self.main_status.setFont(QFont("Arial", 12))
        self.main_status.setStyleSheet("color: #ecf0f1;")

        # Logo placeholder
        logo_label = QLabel("🏥")
        logo_label.setFont(QFont("Arial", 24))

        header_layout.addWidget(logo_label)
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(self.main_status)

        layout.addWidget(header_frame)

    def create_agent_status_section(self, parent):
        """Create agent status monitoring section"""
        agent_group = QGroupBox("Agent Status Monitor")
        agent_layout = QVBoxLayout(agent_group)

        # Workflow phase indicator
        self.phase_label = QLabel("Phase: Ready for Execution")
        self.phase_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.phase_label.setStyleSheet("color: #2c3e50; padding: 5px;")
        agent_layout.addWidget(self.phase_label)

        # Agent status grid
        agent_scroll = QScrollArea()
        agent_widget = QWidget()
        self.agent_grid = QGridLayout(agent_widget)

        # Create agent status widgets
        self.agent_widgets = {}
        agents_info = [
            ("profile", "Profile Analysis\n(Demographics & Risk)"),
            ("history", "History Analysis\n(Medical Records)"),
            ("imaging", "Medical Imaging\n(X-ray/MRI/CT)"),
            ("medication", "Medication Review\n(Drug Interactions)"),
            ("consolidation", "Data Consolidation\n(Synthesis)"),
            ("staff", "Staff Availability\n(Scheduling)"),
            ("summary", "Visit Summary\n(Preparation)")
        ]

        for i, (agent_id, display_name) in enumerate(agents_info):
            widget = AgentStatusWidget(agent_id, display_name)
            self.agent_widgets[agent_id] = widget
            row, col = divmod(i, 4)
            self.agent_grid.addWidget(widget, row, col)

        agent_scroll.setWidget(agent_widget)
        agent_scroll.setWidgetResizable(True)
        agent_layout.addWidget(agent_scroll)

        parent.addWidget(agent_group)

    def create_results_section(self, parent):
        """Create results display section"""
        results_group = QGroupBox("Analysis Results")
        results_layout = QVBoxLayout(results_group)

        # Tabs for different views
        self.results_tabs = QTabWidget()

        # Patient Summary Tab
        self.patient_summary_widget = PatientSummaryWidget()
        self.results_tabs.addTab(self.patient_summary_widget, "Patient Summary")

        # Detailed Results Tab
        self.detailed_results = SmoothStreamingDisplay()
        self.detailed_results.setMaximumHeight(300)
        self.results_tabs.addTab(self.detailed_results, "Detailed Analysis")

        # Workflow Log Tab
        self.workflow_log = QTextEdit()
        self.workflow_log.setMaximumHeight(300)
        self.workflow_log.setStyleSheet("""
            QTextEdit {
                background-color: #2c3e50;
                color: #ecf0f1;
                font-family: monospace;
                font-size: 10px;
                border: 1px solid #34495e;
            }
        """)
        self.results_tabs.addTab(self.workflow_log, "System Log")

        results_layout.addWidget(self.results_tabs)
        parent.addWidget(results_group)

    def create_control_buttons(self, layout):
        """Create control buttons"""
        button_layout = QHBoxLayout()

        # Start workflow button
        self.start_button = MinimalButton("🚀 Start Night Automation", success_color="#27ae60")
        self.start_button.clicked.connect(self.start_workflow)

        # Stop workflow button
        self.stop_button = MinimalButton("⏹️ Stop Workflow", success_color="#e74c3c")
        self.stop_button.clicked.connect(self.stop_workflow)
        self.stop_button.setEnabled(False)

        # Export results button
        self.export_button = MinimalButton("📊 Export Results", success_color="#3498db")
        self.export_button.clicked.connect(self.export_results)
        self.export_button.setEnabled(False)

        # Clear log button
        self.clear_log_button = MinimalButton("🗑️ Clear Log", success_color="#95a5a6")
        self.clear_log_button.clicked.connect(self.clear_log)

        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        button_layout.addStretch()
        button_layout.addWidget(self.export_button)
        button_layout.addWidget(self.clear_log_button)

        layout.addLayout(button_layout)

    def setup_orchestrator(self):
        """Setup healthcare orchestrator"""
        try:
            # Get data path relative to current directory
            current_dir = Path(__file__).parent.parent
            data_path = current_dir / "data"

            self.orchestrator = HealthcareOrchestrator(str(data_path))

            # Connect orchestrator signals
            self.orchestrator.workflow_started.connect(self.on_workflow_started)
            self.orchestrator.workflow_completed.connect(self.on_workflow_completed)
            self.orchestrator.agent_status_update.connect(self.on_agent_status_update)
            self.orchestrator.agent_progress_update.connect(self.on_agent_progress_update)
            self.orchestrator.agent_completed.connect(self.on_agent_completed)
            self.orchestrator.workflow_error.connect(self.on_workflow_error)

            self.log_message("Healthcare orchestrator initialized successfully")

        except Exception as e:
            self.log_message(f"Failed to initialize orchestrator: {e}")
            QMessageBox.critical(self, "Initialization Error",
                               f"Failed to initialize healthcare system:\n{e}")

    def start_workflow(self):
        """Start the healthcare workflow"""
        if self.orchestrator:
            self.log_message("Starting healthcare workflow...")
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            self.export_button.setEnabled(False)

            self.orchestrator.start_workflow()

    def stop_workflow(self):
        """Stop the healthcare workflow"""
        if self.orchestrator:
            self.log_message("Stopping workflow...")
            self.orchestrator.stop_workflow()
            self.reset_ui_state()

    def export_results(self):
        """Export workflow results"""
        if self.orchestrator:
            export_path = Path.home() / "Desktop" / "healthcare_exports"
            export_path.mkdir(exist_ok=True)

            if self.orchestrator.export_results(str(export_path)):
                self.log_message(f"Results exported to {export_path}")
                QMessageBox.information(self, "Export Successful",
                                      f"Results exported to:\n{export_path}")
            else:
                QMessageBox.warning(self, "Export Failed",
                                  "Failed to export results. Check log for details.")

    def clear_log(self):
        """Clear the workflow log"""
        self.workflow_log.clear()

    def reset_ui_state(self):
        """Reset UI to initial state"""
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.main_status.setText("System Ready")
        self.phase_label.setText("Phase: Ready for Execution")

        # Reset agent widgets
        for widget in self.agent_widgets.values():
            widget.update_status("Ready")
            widget.update_progress(0)

    # Orchestrator event handlers
    def on_workflow_started(self):
        """Handle workflow started"""
        self.main_status.setText("Workflow Running...")
        self.phase_label.setText("Phase 1: Parallel Data Analysis")
        self.log_message("=== HEALTHCARE WORKFLOW STARTED ===")

    def on_workflow_completed(self, results: Dict[str, Any]):
        """Handle workflow completion"""
        self.main_status.setText("Workflow Completed")
        self.phase_label.setText("Phase: Analysis Complete")
        self.export_button.setEnabled(True)

        self.log_message("=== HEALTHCARE WORKFLOW COMPLETED ===")

        # Update patient summary
        if "consolidation" in results:
            self.patient_summary_widget.update_summary(results["consolidation"])

        # Display summary in detailed results
        summary = self.orchestrator.get_results_summary()
        self.detailed_results.append_text(f"Workflow Summary:\n{self.format_summary(summary)}")

        self.reset_ui_state()

    def on_agent_status_update(self, agent_name: str, status: str):
        """Handle agent status updates"""
        if agent_name in self.agent_widgets:
            self.agent_widgets[agent_name].update_status(status)

        self.log_message(f"[{agent_name.upper()}] {status}")

        # Update phase based on agent progression
        if "consolidation" in agent_name.lower() and "starting" in status.lower():
            self.phase_label.setText("Phase 2: Data Consolidation")
        elif "staff" in agent_name.lower() and "starting" in status.lower():
            self.phase_label.setText("Phase 3: Final Processing")

    def on_agent_progress_update(self, agent_name: str, progress: int):
        """Handle agent progress updates"""
        if agent_name in self.agent_widgets:
            self.agent_widgets[agent_name].update_progress(progress)

    def on_agent_completed(self, agent_name: str, result: Dict[str, Any]):
        """Handle agent completion"""
        if agent_name in self.agent_widgets:
            self.agent_widgets[agent_name].update_status("Completed")
            self.agent_widgets[agent_name].update_progress(100)

        self.log_message(f"[{agent_name.upper()}] Analysis completed successfully")

        # Show brief result summary
        if "analysis_type" in result:
            analysis_type = result["analysis_type"]
            if "patients_analyzed" in result:
                count = result["patients_analyzed"]
                self.log_message(f"  └─ {analysis_type}: {count} patients processed")

    def on_workflow_error(self, error_message: str):
        """Handle workflow errors"""
        self.main_status.setText("Workflow Error")
        self.log_message(f"ERROR: {error_message}")
        QMessageBox.critical(self, "Workflow Error", error_message)
        self.reset_ui_state()

    def log_message(self, message: str):
        """Add message to workflow log"""
        timestamp = QTimer().currentTime().toString("hh:mm:ss")
        log_entry = f"[{timestamp}] {message}"
        self.workflow_log.append(log_entry)

        # Auto-scroll to bottom
        scrollbar = self.workflow_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def format_summary(self, summary: Dict[str, Any]) -> str:
        """Format results summary for display"""
        lines = []
        lines.append(f"Total Agents: {summary.get('total_agents', 0)}")
        lines.append(f"Completed: {summary.get('completed_agents', 0)}")

        if "patient_statistics" in summary:
            stats = summary["patient_statistics"]
            lines.append(f"\nPatient Statistics:")
            lines.append(f"  Total Patients: {stats.get('total_patients', 0)}")

            if "risk_distribution" in stats:
                lines.append(f"  Risk Distribution:")
                for risk, count in stats["risk_distribution"].items():
                    lines.append(f"    {risk}: {count}")

        return "\n".join(lines)

def main():
    """Main entry point for healthcare dashboard"""
    app = QApplication(sys.argv)

    # Set application properties
    app.setApplicationName("Healthcare AI Agent Dashboard")
    app.setApplicationVersion("1.0")

    # Create and show dashboard
    dashboard = HealthcareDashboard()
    dashboard.show()

    return app.exec()

if __name__ == "__main__":
    sys.exit(main())