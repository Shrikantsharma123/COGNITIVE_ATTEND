"""
Enhanced database module for comprehensive attendance tracking.
Tracks attendance with date, time, and automatic present/absent marking.
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, date, timezone
from pathlib import Path
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, asdict, field
import logging

import pandas as pd

LOGGER = logging.getLogger(__name__)


@dataclass
class AttendanceRecord:
    """Single attendance record with comprehensive information."""
    person_id: str
    date: str  # YYYY-MM-DD format
    status: str  # "present" or "absent"
    first_seen: Optional[str] = None  # ISO timestamp
    last_seen: Optional[str] = None  # ISO timestamp
    check_in_time: Optional[str] = None  # ISO timestamp
    check_out_time: Optional[str] = None  # ISO timestamp
    total_detections: int = 0
    confidence_avg: Optional[float] = None
    confidence_max: Optional[float] = None
    session_type: str = "default"  # "morning", "afternoon", "evening", "default"
    evidence_files: List[str] = field(default_factory=list)
    notes: str = ""

    def to_dict(self) -> dict:
        """Convert to dictionary for CSV export."""
        return {
            "Person ID": self.person_id,
            "Date": self.date,
            "Status": self.status.capitalize(),
            "Check-In Time": self.check_in_time or "",
            "Check-Out Time": self.check_out_time or "",
            "First Seen": self.first_seen or "",
            "Last Seen": self.last_seen or "",
            "Total Detections": self.total_detections,
            "Avg Confidence": f"{self.confidence_avg:.4f}" if self.confidence_avg else "",
            "Max Confidence": f"{self.confidence_max:.4f}" if self.confidence_max else "",
            "Session": self.session_type,
            "Evidence Count": len(self.evidence_files),
            "Notes": self.notes,
        }


class AttendanceDatabase:
    """
    Comprehensive attendance database that automatically tracks present/absent status.
    Maintains daily records and can track multiple sessions per day.
    """

    def __init__(self, db_path: Path, roster: Optional[List[str]] = None, skip_today: bool = True):
        """
        Initialize attendance database.
        
        Args:
            db_path: Path to CSV database file
            roster: List of person IDs to track (if None, will be populated from detections)
            skip_today: If True, skip loading today's records (for fresh session start)
        """
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.roster: Set[str] = set(roster) if roster else set()
        self._records: Dict[str, Dict[str, AttendanceRecord]] = {}  # {date: {person_id: record}}
        self._load_existing(skip_today=skip_today)

    def _load_existing(self, skip_today: bool = True) -> None:
        """
        Load existing records from CSV file.
        
        Args:
            skip_today: If True, skip loading today's records (for fresh session start)
        """
        if not self.db_path.exists():
            return

        try:
            df = pd.read_csv(self.db_path)
            if df.empty:
                return

            today = datetime.now(tz=timezone.utc).date().isoformat()

            for _, row in df.iterrows():
                person_id = str(row.get("Person ID", ""))
                record_date = str(row.get("Date", ""))
                
                if not person_id or not record_date:
                    continue

                # Skip today's records if skip_today is True (for fresh session)
                if skip_today and record_date == today:
                    # Still add to roster but don't load the record
                    self.roster.add(person_id)
                    continue

                self.roster.add(person_id)
                
                if record_date not in self._records:
                    self._records[record_date] = {}

                record = AttendanceRecord(
                    person_id=person_id,
                    date=record_date,
                    status=str(row.get("Status", "absent")).lower(),
                    first_seen=str(row.get("First Seen", "")) or None,
                    last_seen=str(row.get("Last Seen", "")) or None,
                    check_in_time=str(row.get("Check-In Time", "")) or None,
                    check_out_time=str(row.get("Check-Out Time", "")) or None,
                    total_detections=int(row.get("Total Detections", 0)),
                    confidence_avg=float(row.get("Avg Confidence", 0)) if pd.notna(row.get("Avg Confidence")) else None,
                    confidence_max=float(row.get("Max Confidence", 0)) if pd.notna(row.get("Max Confidence")) else None,
                    session_type=str(row.get("Session", "default")),
                    notes=str(row.get("Notes", "")),
                )
                self._records[record_date][person_id] = record
        except Exception as e:
            LOGGER.warning(f"Could not load existing database: {e}")

    def mark_present(
        self,
        person_id: str,
        timestamp: Optional[str] = None,
        confidence: float = 0.0,
        evidence_file: Optional[str] = None,
        session_type: str = "default",
    ) -> None:
        """
        Mark a person as present for today.
        
        Args:
            person_id: ID of the person
            timestamp: ISO timestamp of detection
            confidence: Confidence score of recognition
            evidence_file: Path to evidence image
            session_type: Type of session (morning/afternoon/evening/default)
        """
        if not timestamp:
            timestamp = datetime.now(tz=timezone.utc).isoformat()
        
        today = datetime.now(tz=timezone.utc).date().isoformat()
        self.roster.add(person_id)

        if today not in self._records:
            self._records[today] = {}

        if person_id not in self._records[today]:
            # Initialize new record
            record = AttendanceRecord(
                person_id=person_id,
                date=today,
                status="present",
                first_seen=timestamp,
                last_seen=timestamp,
                check_in_time=timestamp,
                total_detections=1,
                confidence_avg=confidence,
                confidence_max=confidence,
                session_type=session_type,
            )
            self._records[today][person_id] = record
        else:
            # Update existing record
            record = self._records[today][person_id]
            record.status = "present"
            record.last_seen = timestamp
            record.total_detections += 1
            
            # Update confidence
            if record.confidence_avg is None:
                record.confidence_avg = confidence
            else:
                # Running average
                n = record.total_detections
                record.confidence_avg = (record.confidence_avg * (n - 1) + confidence) / n
            
            if record.confidence_max is None or confidence > record.confidence_max:
                record.confidence_max = confidence

            # Update check-in if this is earlier
            if record.check_in_time is None or timestamp < record.check_in_time:
                record.check_in_time = timestamp

            # Update check-out if this is later
            if record.check_out_time is None or timestamp > record.check_out_time:
                record.check_out_time = timestamp

        if evidence_file:
            if evidence_file not in record.evidence_files:
                record.evidence_files.append(evidence_file)

    def mark_absent(self, person_id: str, date_str: Optional[str] = None) -> None:
        """
        Mark a person as absent for a specific date.
        
        Args:
            person_id: ID of the person
            date_str: Date in YYYY-MM-DD format (defaults to today)
        """
        if not date_str:
            date_str = datetime.now(tz=timezone.utc).date().isoformat()
        
        self.roster.add(person_id)

        if date_str not in self._records:
            self._records[date_str] = {}

        if person_id not in self._records[date_str]:
            record = AttendanceRecord(
                person_id=person_id,
                date=date_str,
                status="absent",
            )
            self._records[date_str][person_id] = record

    def clear_today(self) -> None:
        """
        Clear today's records to start fresh for a new session.
        This ensures only current session data is shown.
        """
        today = datetime.now(tz=timezone.utc).date().isoformat()
        if today in self._records:
            # Clear today's records but keep roster
            self._records[today] = {}
            LOGGER.info(f"Cleared today's ({today}) records for fresh session start")

    def ensure_absentees(self, date_str: Optional[str] = None) -> None:
        """
        Mark all roster members as absent for a date if they haven't been marked present.
        
        Args:
            date_str: Date in YYYY-MM-DD format (defaults to today)
        """
        if not date_str:
            date_str = datetime.now(tz=timezone.utc).date().isoformat()

        if date_str not in self._records:
            self._records[date_str] = {}

        for person_id in self.roster:
            if person_id not in self._records[date_str]:
                self.mark_absent(person_id, date_str)
            elif self._records[date_str][person_id].status != "present":
                self._records[date_str][person_id].status = "absent"

    def get_today_summary(self) -> List[AttendanceRecord]:
        """Get all records for today."""
        today = datetime.now(tz=timezone.utc).date().isoformat()
        if today not in self._records:
            return []
        return list(self._records[today].values())

    def get_date_summary(self, date_str: str) -> List[AttendanceRecord]:
        """Get all records for a specific date."""
        if date_str not in self._records:
            return []
        return list(self._records[date_str].values())

    def set_live_status(self, person_id: str, is_present: bool, timestamp: Optional[str] = None) -> None:
        if not timestamp:
            timestamp = datetime.now(tz=timezone.utc).isoformat()
        today = datetime.now(tz=timezone.utc).date().isoformat()
        self.roster.add(person_id)
        if today not in self._records:
            self._records[today] = {}
        if is_present:
            if person_id not in self._records[today]:
                record = AttendanceRecord(
                    person_id=person_id,
                    date=today,
                    status="present",
                    first_seen=timestamp,
                    last_seen=timestamp,
                    check_in_time=timestamp,
                    total_detections=1,
                    confidence_avg=None,
                    confidence_max=None,
                )
                self._records[today][person_id] = record
            else:
                record = self._records[today][person_id]
                record.status = "present"
                record.last_seen = timestamp
                if not record.check_in_time:
                    record.check_in_time = timestamp
                if not record.first_seen:
                    record.first_seen = timestamp
        else:
            if person_id not in self._records[today]:
                record = AttendanceRecord(
                    person_id=person_id,
                    date=today,
                    status="absent",
                )
                self._records[today][person_id] = record
            else:
                record = self._records[today][person_id]
                record.status = "absent"
                if record.last_seen and not record.check_out_time:
                    record.check_out_time = record.last_seen

    def save(self, output_path: Optional[Path] = None) -> None:
        """
        Save database to CSV file.
        
        Args:
            output_path: Path to save CSV (defaults to self.db_path)
        """
        if output_path is None:
            output_path = self.db_path

        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Collect all records
        all_records: List[AttendanceRecord] = []
        for date_str in sorted(self._records.keys(), reverse=True):  # Most recent first
            for person_id in sorted(self._records[date_str].keys()):
                all_records.append(self._records[date_str][person_id])

        if not all_records:
            # Create empty file with headers
            fieldnames = [
                "Person ID", "Date", "Status", "Check-In Time", "Check-Out Time",
                "First Seen", "Last Seen", "Total Detections",
                "Avg Confidence", "Max Confidence", "Session", "Evidence Count", "Notes"
            ]
            with output_path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
            return

        # Convert to DataFrame and save
        rows = [record.to_dict() for record in all_records]
        df = pd.DataFrame(rows)
        df.to_csv(output_path, index=False, encoding="utf-8")

    def get_statistics(self, date_str: Optional[str] = None) -> Dict[str, int]:
        """
        Get attendance statistics for a date.
        
        Returns:
            Dictionary with 'present', 'absent', 'total' counts
        """
        if not date_str:
            date_str = datetime.now(tz=timezone.utc).date().isoformat()

        if date_str not in self._records:
            return {"present": 0, "absent": len(self.roster), "total": len(self.roster)}

        present = sum(1 for r in self._records[date_str].values() if r.status == "present")
        absent = sum(1 for r in self._records[date_str].values() if r.status == "absent")
        total = len(self.roster)

        return {"present": present, "absent": absent, "total": total}

