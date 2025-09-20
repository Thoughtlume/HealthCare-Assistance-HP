#!/usr/bin/env python3
"""
Encrypted Local Database for Healthcare Data
HIPAA-compliant local storage with encryption
"""

import sqlite3
import json
import hashlib
from pathlib import Path
from typing import Dict, Any, List, Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os
import logging

class EncryptedHealthcareDB:
    """Encrypted database for healthcare data storage"""

    def __init__(self, db_path: str, password: str = "healthcare_poc_2024"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        # Generate encryption key from password
        self.encryption_key = self._generate_key(password)
        self.cipher = Fernet(self.encryption_key)

        # Setup logging
        self.logger = logging.getLogger("EncryptedHealthcareDB")

        # Initialize database
        self.init_database()

    def _generate_key(self, password: str) -> bytes:
        """Generate encryption key from password"""
        password_bytes = password.encode()
        salt = b'healthcare_salt_2024'  # In production, use random salt per installation

        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password_bytes))
        return key

    def init_database(self):
        """Initialize database tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Patient data table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS patients (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        patient_id TEXT UNIQUE NOT NULL,
                        encrypted_data TEXT NOT NULL,
                        data_hash TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')

                # Analysis results table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS analysis_results (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        patient_id TEXT NOT NULL,
                        agent_type TEXT NOT NULL,
                        encrypted_results TEXT NOT NULL,
                        result_hash TEXT NOT NULL,
                        analysis_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
                    )
                ''')

                # Workflow sessions table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS workflow_sessions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT UNIQUE NOT NULL,
                        start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        end_time TIMESTAMP,
                        status TEXT NOT NULL,
                        encrypted_summary TEXT,
                        agents_completed INTEGER DEFAULT 0,
                        total_patients INTEGER DEFAULT 0
                    )
                ''')

                # Audit log table (for HIPAA compliance)
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS audit_log (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        action TEXT NOT NULL,
                        patient_id TEXT,
                        user_id TEXT DEFAULT 'system',
                        ip_address TEXT,
                        details TEXT
                    )
                ''')

                conn.commit()
                self.logger.info("Database initialized successfully")

        except Exception as e:
            self.logger.error(f"Failed to initialize database: {e}")
            raise

    def encrypt_data(self, data: Any) -> str:
        """Encrypt data for storage"""
        try:
            json_data = json.dumps(data, default=str)
            encrypted_data = self.cipher.encrypt(json_data.encode())
            return base64.urlsafe_b64encode(encrypted_data).decode()
        except Exception as e:
            self.logger.error(f"Failed to encrypt data: {e}")
            raise

    def decrypt_data(self, encrypted_data: str) -> Any:
        """Decrypt data from storage"""
        try:
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode())
            decrypted_data = self.cipher.decrypt(encrypted_bytes)
            return json.loads(decrypted_data.decode())
        except Exception as e:
            self.logger.error(f"Failed to decrypt data: {e}")
            raise

    def calculate_hash(self, data: Any) -> str:
        """Calculate hash for data integrity"""
        json_data = json.dumps(data, sort_keys=True, default=str)
        return hashlib.sha256(json_data.encode()).hexdigest()

    def log_audit_event(self, action: str, patient_id: Optional[str] = None,
                       details: Optional[str] = None):
        """Log audit event for HIPAA compliance"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO audit_log (action, patient_id, details)
                    VALUES (?, ?, ?)
                ''', (action, patient_id, details))
                conn.commit()
        except Exception as e:
            self.logger.error(f"Failed to log audit event: {e}")

    def store_patient_data(self, patient_id: str, patient_data: Dict[str, Any]) -> bool:
        """Store encrypted patient data"""
        try:
            encrypted_data = self.encrypt_data(patient_data)
            data_hash = self.calculate_hash(patient_data)

            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Insert or update patient data
                cursor.execute('''
                    INSERT OR REPLACE INTO patients
                    (patient_id, encrypted_data, data_hash, updated_at)
                    VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ''', (patient_id, encrypted_data, data_hash))

                conn.commit()

            self.log_audit_event("STORE_PATIENT_DATA", patient_id,
                                f"Patient data stored/updated")
            return True

        except Exception as e:
            self.logger.error(f"Failed to store patient data: {e}")
            self.log_audit_event("STORE_PATIENT_DATA_ERROR", patient_id, str(e))
            return False

    def retrieve_patient_data(self, patient_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve and decrypt patient data"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT encrypted_data, data_hash FROM patients
                    WHERE patient_id = ?
                ''', (patient_id,))

                result = cursor.fetchone()
                if not result:
                    return None

                encrypted_data, stored_hash = result
                patient_data = self.decrypt_data(encrypted_data)

                # Verify data integrity
                calculated_hash = self.calculate_hash(patient_data)
                if calculated_hash != stored_hash:
                    raise ValueError("Data integrity check failed")

                self.log_audit_event("RETRIEVE_PATIENT_DATA", patient_id,
                                   "Patient data accessed")
                return patient_data

        except Exception as e:
            self.logger.error(f"Failed to retrieve patient data: {e}")
            self.log_audit_event("RETRIEVE_PATIENT_DATA_ERROR", patient_id, str(e))
            return None

    def store_analysis_results(self, patient_id: str, agent_type: str,
                             results: Dict[str, Any]) -> bool:
        """Store encrypted analysis results"""
        try:
            encrypted_results = self.encrypt_data(results)
            result_hash = self.calculate_hash(results)

            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO analysis_results
                    (patient_id, agent_type, encrypted_results, result_hash)
                    VALUES (?, ?, ?, ?)
                ''', (patient_id, agent_type, encrypted_results, result_hash))

                conn.commit()

            self.log_audit_event("STORE_ANALYSIS_RESULTS", patient_id,
                                f"Analysis results stored for {agent_type}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to store analysis results: {e}")
            return False

    def retrieve_analysis_results(self, patient_id: str,
                                agent_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve analysis results for a patient"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                if agent_type:
                    cursor.execute('''
                        SELECT agent_type, encrypted_results, result_hash, analysis_timestamp
                        FROM analysis_results
                        WHERE patient_id = ? AND agent_type = ?
                        ORDER BY analysis_timestamp DESC
                    ''', (patient_id, agent_type))
                else:
                    cursor.execute('''
                        SELECT agent_type, encrypted_results, result_hash, analysis_timestamp
                        FROM analysis_results
                        WHERE patient_id = ?
                        ORDER BY analysis_timestamp DESC
                    ''', (patient_id,))

                results = []
                for row in cursor.fetchall():
                    agent_type, encrypted_results, result_hash, timestamp = row

                    # Decrypt and verify results
                    decrypted_results = self.decrypt_data(encrypted_results)
                    calculated_hash = self.calculate_hash(decrypted_results)

                    if calculated_hash == result_hash:
                        results.append({
                            "agent_type": agent_type,
                            "results": decrypted_results,
                            "timestamp": timestamp
                        })

                self.log_audit_event("RETRIEVE_ANALYSIS_RESULTS", patient_id,
                                   f"Retrieved {len(results)} analysis results")
                return results

        except Exception as e:
            self.logger.error(f"Failed to retrieve analysis results: {e}")
            return []

    def start_workflow_session(self, session_id: str) -> bool:
        """Start a new workflow session"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO workflow_sessions (session_id, status)
                    VALUES (?, 'STARTED')
                ''', (session_id,))
                conn.commit()

            self.log_audit_event("START_WORKFLOW_SESSION", None,
                               f"Workflow session {session_id} started")
            return True

        except Exception as e:
            self.logger.error(f"Failed to start workflow session: {e}")
            return False

    def update_workflow_session(self, session_id: str, status: str,
                              agents_completed: int = 0, total_patients: int = 0,
                              summary: Optional[Dict[str, Any]] = None) -> bool:
        """Update workflow session status"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                if summary:
                    encrypted_summary = self.encrypt_data(summary)
                    cursor.execute('''
                        UPDATE workflow_sessions
                        SET status = ?, agents_completed = ?, total_patients = ?,
                            encrypted_summary = ?, end_time = CURRENT_TIMESTAMP
                        WHERE session_id = ?
                    ''', (status, agents_completed, total_patients,
                          encrypted_summary, session_id))
                else:
                    cursor.execute('''
                        UPDATE workflow_sessions
                        SET status = ?, agents_completed = ?, total_patients = ?
                        WHERE session_id = ?
                    ''', (status, agents_completed, total_patients, session_id))

                conn.commit()

            self.log_audit_event("UPDATE_WORKFLOW_SESSION", None,
                               f"Workflow session {session_id} updated: {status}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to update workflow session: {e}")
            return False

    def get_workflow_sessions(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent workflow sessions"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT session_id, start_time, end_time, status,
                           agents_completed, total_patients, encrypted_summary
                    FROM workflow_sessions
                    ORDER BY start_time DESC
                    LIMIT ?
                ''', (limit,))

                sessions = []
                for row in cursor.fetchall():
                    (session_id, start_time, end_time, status,
                     agents_completed, total_patients, encrypted_summary) = row

                    session_data = {
                        "session_id": session_id,
                        "start_time": start_time,
                        "end_time": end_time,
                        "status": status,
                        "agents_completed": agents_completed,
                        "total_patients": total_patients
                    }

                    if encrypted_summary:
                        session_data["summary"] = self.decrypt_data(encrypted_summary)

                    sessions.append(session_data)

                return sessions

        except Exception as e:
            self.logger.error(f"Failed to get workflow sessions: {e}")
            return []

    def get_audit_log(self, patient_id: Optional[str] = None,
                     limit: int = 100) -> List[Dict[str, Any]]:
        """Get audit log entries"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                if patient_id:
                    cursor.execute('''
                        SELECT timestamp, action, patient_id, user_id, details
                        FROM audit_log
                        WHERE patient_id = ?
                        ORDER BY timestamp DESC
                        LIMIT ?
                    ''', (patient_id, limit))
                else:
                    cursor.execute('''
                        SELECT timestamp, action, patient_id, user_id, details
                        FROM audit_log
                        ORDER BY timestamp DESC
                        LIMIT ?
                    ''', (limit,))

                log_entries = []
                for row in cursor.fetchall():
                    timestamp, action, patient_id, user_id, details = row
                    log_entries.append({
                        "timestamp": timestamp,
                        "action": action,
                        "patient_id": patient_id,
                        "user_id": user_id,
                        "details": details
                    })

                return log_entries

        except Exception as e:
            self.logger.error(f"Failed to get audit log: {e}")
            return []

    def delete_patient_data(self, patient_id: str) -> bool:
        """Delete patient data (with audit trail)"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Delete patient data
                cursor.execute('DELETE FROM patients WHERE patient_id = ?', (patient_id,))

                # Delete analysis results
                cursor.execute('DELETE FROM analysis_results WHERE patient_id = ?', (patient_id,))

                conn.commit()

            self.log_audit_event("DELETE_PATIENT_DATA", patient_id,
                               "Patient data permanently deleted")
            return True

        except Exception as e:
            self.logger.error(f"Failed to delete patient data: {e}")
            return False

    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Count patients
                cursor.execute('SELECT COUNT(*) FROM patients')
                patient_count = cursor.fetchone()[0]

                # Count analysis results
                cursor.execute('SELECT COUNT(*) FROM analysis_results')
                analysis_count = cursor.fetchone()[0]

                # Count workflow sessions
                cursor.execute('SELECT COUNT(*) FROM workflow_sessions')
                session_count = cursor.fetchone()[0]

                # Count audit entries
                cursor.execute('SELECT COUNT(*) FROM audit_log')
                audit_count = cursor.fetchone()[0]

                # Database file size
                db_size = self.db_path.stat().st_size if self.db_path.exists() else 0

                return {
                    "patient_count": patient_count,
                    "analysis_count": analysis_count,
                    "session_count": session_count,
                    "audit_count": audit_count,
                    "database_size_bytes": db_size,
                    "database_size_mb": round(db_size / (1024 * 1024), 2)
                }

        except Exception as e:
            self.logger.error(f"Failed to get database stats: {e}")
            return {}

    def close(self):
        """Close database connection and cleanup"""
        self.log_audit_event("DATABASE_CLOSE", None, "Database connection closed")