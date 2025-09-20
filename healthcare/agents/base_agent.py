#!/usr/bin/env python3
"""
Base Healthcare Agent Class
"""

import json
import logging
from typing import Dict, Any, List
from PyQt6.QtCore import QThread, pyqtSignal
from pathlib import Path

class BaseHealthcareAgent(QThread):
    """Base class for all healthcare agents"""

    # Signals for UI updates
    status_update = pyqtSignal(str, str)  # agent_name, status
    progress_update = pyqtSignal(str, int)  # agent_name, progress_percentage
    result_ready = pyqtSignal(str, dict)  # agent_name, result_data
    error_occurred = pyqtSignal(str, str)  # agent_name, error_message

    def __init__(self, agent_name: str, data_path: str):
        super().__init__()
        self.agent_name = agent_name
        self.data_path = Path(data_path)
        self.result = {}
        self.is_running = False

        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(f"HealthcareAgent.{agent_name}")

    def run(self):
        """Main execution method - override in subclasses"""
        try:
            self.is_running = True
            self.status_update.emit(self.agent_name, "Starting")
            self.progress_update.emit(self.agent_name, 0)

            # Execute agent-specific logic
            self.execute()

            self.progress_update.emit(self.agent_name, 100)
            self.status_update.emit(self.agent_name, "Completed")
            self.result_ready.emit(self.agent_name, self.result)

        except Exception as e:
            self.logger.error(f"Error in {self.agent_name}: {str(e)}")
            self.error_occurred.emit(self.agent_name, str(e))
        finally:
            self.is_running = False

    def execute(self):
        """Override this method in subclasses"""
        raise NotImplementedError("Subclasses must implement execute method")

    def load_json_file(self, file_path: Path) -> Dict[str, Any]:
        """Load JSON data from file"""
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.warning(f"File not found: {file_path}")
            return {}
        except json.JSONDecodeError as e:
            self.logger.error(f"JSON decode error in {file_path}: {e}")
            return {}

    def save_result(self, data: Dict[str, Any], filename: str):
        """Save result data to file"""
        output_path = self.data_path / "results" / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)

        self.logger.info(f"Result saved to {output_path}")

    def stop(self):
        """Stop the agent execution"""
        self.is_running = False
        self.terminate()