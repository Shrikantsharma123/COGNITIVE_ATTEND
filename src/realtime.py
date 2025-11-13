"""
Realtime attendance capture utilities.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
import time
from pathlib import Path
from typing import Dict, Iterable, List, Tuple, Optional

import cv2
import numpy as np

from .session import AttendanceSession, SessionRecord
from .tracker import AttendanceEvent, AttendanceTracker
from .database import AttendanceDatabase
from .build_encodings import generate_encodings, save_encodings

LOGGER = logging.getLogger(__name__)


class RealtimeAttendanceSystem:
    """
    Capture frames from a video source, recognize faces, and log attendance events.
    """

    def __init__(
        self,
        tracker: AttendanceTracker,
        session: AttendanceSession,
        summary_path: Path,
        camera_index: int = 0,
        frame_skip: int = 2,
        cooldown_seconds: float = 30.0,
        display: bool = False,
        save_evidence: bool = True,
        use_database: bool = True,
        database_path: Optional[Path] = None,
    ) -> None:
        self.tracker = tracker
        self.session = session
        self.summary_path = summary_path
        self.camera_index = camera_index
        self.frame_skip = max(1, frame_skip)
        self.cooldown_seconds = cooldown_seconds
        self.display = display
        self.save_evidence = save_evidence
        self.last_seen: Dict[str, float] = {}
        self._last_db_save = time.time()
        self._db_save_interval = 2.0  # Save database every 2 seconds
        self._reload_interval = 3.0
        self._last_reload_check = 0.0
        self._dataset_dir = Path("data/known_faces")
        self._encodings_path = self.tracker.config.known_embeddings_path
        self._dataset_signature: List[Tuple[str, float, int]] = []
        self._live_absence_window = 5.0
        
        # Enhanced database for comprehensive tracking
        if use_database:
            if database_path is None:
                database_path = summary_path.parent / "attendance_database.csv"
            roster = list(session.records.keys()) if hasattr(session, 'records') else None
            # Skip loading today's records to start fresh
            self.database = AttendanceDatabase(database_path, roster=roster, skip_today=True)
        else:
            self.database = None

    def run(self) -> None:
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            raise RuntimeError(f"Unable to open camera index {self.camera_index}")

        # Optimize camera settings for better clarity and multi-face detection
        self._configure_camera(cap)
        
        LOGGER.info("Realtime attendance started on camera index %s", self.camera_index)
        frame_counter = 0
        
        # Clear all files for fresh session start
        self._clear_session_files()
        
        # Ensure today's records are cleared for fresh session start
        if self.database:
            self.database.clear_today()
            LOGGER.info("Starting fresh session - today's records cleared")
        
        self.session.ensure_absentees()
        self._write_summary()
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    LOGGER.warning("Failed to read frame from camera; stopping.")
                    break

                frame_counter += 1
                if frame_counter % self.frame_skip != 0:
                    continue

                # Enhance frame for better clarity and face detection
                enhanced_frame = self._enhance_frame(frame)
                
                # Convert to RGB for face recognition
                rgb_frame = cv2.cvtColor(enhanced_frame, cv2.COLOR_BGR2RGB)
                
                if time.time() - self._last_reload_check >= self._reload_interval:
                    self._check_and_reload_known_faces()
                    self._last_reload_check = time.time()

                
                
                
                # Detect and recognize ALL faces in the frame (with locations for rendering)
                result = self.tracker.pipeline.run_on_array(rgb_frame, return_locations=True)
                if isinstance(result, tuple):
                    matches, face_locations = result
                else:
                    matches = result
                    face_locations = []

                now_ts = time.time()
                for pid, _, _ in matches:
                    if pid != "unknown":
                        self.last_seen[pid] = now_ts

                recognized = self._filter_matches(matches)
                
                # Log multiple face detection
                if len(matches) > 0:
                    LOGGER.info(f"Detected {len(matches)} face(s), recognized {len(recognized)} person(s)")

                if recognized:
                    events = self.tracker.log_matches(
                        recognized, source=f"camera:{self.camera_index}"
                    )
                    self.session.ingest(events)
                    
                    # Update enhanced database in real-time
                    if self.database:
                        for event in events:
                            evidence_file = None
                            if self.save_evidence:
                                evidence_file = self._get_evidence_path(event)
                            self.database.mark_present(
                                person_id=event.person_id,
                                timestamp=event.timestamp,
                                confidence=event.confidence,
                                evidence_file=evidence_file,
                            )
                        # Save database immediately after detection (real-time update)
                        self.database.ensure_absentees()
                        self.database.save()
                        self._last_db_save = time.time()
                    
                    if self.save_evidence:
                        self._persist_evidence(frame, events)

                # Update summary periodically (for real-time updates)
                # Save database every few seconds to avoid too frequent writes
                current_time = time.time()
                if current_time - self._last_db_save >= self._db_save_interval:
                    self._write_summary()
                    self._last_db_save = current_time
                else:
                    # Still update session summary more frequently
                    timestamp = datetime.utcnow().replace(tzinfo=timezone.utc).isoformat()
                    self.session.save(self.summary_path, summary_time=timestamp)

                if self.display and not self._render(enhanced_frame, matches, face_locations):
                    break
                self._update_live_presence()
        finally:
            cap.release()
            if self.display:
                cv2.destroyAllWindows()
            
            # Finalize database - mark absentees
            if self.database:
                self.database.ensure_absentees()
                self.database.save()
                stats = self.database.get_statistics()
                LOGGER.info("Attendance statistics: %d present, %d absent, %d total", 
                           stats['present'], stats['absent'], stats['total'])
            
            LOGGER.info("Realtime attendance stopped.")

    def _filter_matches(
        self, matches: Iterable[Tuple[str, float, dict]]
    ) -> List[Tuple[str, float, dict]]:
        now = time.time()
        filtered: List[Tuple[str, float, dict]] = []
        for person_id, distance, metadata in matches:
            if person_id == "unknown":
                continue
            last_seen = self.last_seen.get(person_id, 0.0)
            if now - last_seen < self.cooldown_seconds:
                continue
            filtered.append((person_id, distance, metadata))
            self.last_seen[person_id] = now
        return filtered

    def _render(self, frame: np.ndarray, matches: List[Tuple[str, float, dict]], face_locations: List[Tuple[int, int, int, int]]) -> bool:
        """Render frame with bounding boxes and labels for all detected faces."""
        annotated = frame.copy()
        
        if face_locations:
            count = min(len(face_locations), len(matches)) if matches else len(face_locations)
            for i in range(count):
                location = face_locations[i]
                x1, y1, x2, y2 = location
                if i < len(matches):
                    person_id, distance, _ = matches[i]
                    if person_id == "unknown":
                        color = (0, 0, 255)
                        label = f"Unknown ({distance:.2f})"
                    else:
                        color = (0, 255, 0)
                        label = f"{person_id} ({distance:.2f})"
                else:
                    color = (0, 0, 255)
                    label = "Unknown"
                cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
                (label_width, label_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                cv2.rectangle(annotated, (x1, y1 - label_height - 10), (x1 + label_width, y1), color, -1)
                cv2.putText(annotated, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)
        
        # Get all recognized names
        recognized_names = [match[0] for match in matches if match[0] != "unknown"]
        unknown_count = sum(1 for match in matches if match[0] == "unknown")
        
        if recognized_names:
            status_text = f"Recognized: {', '.join(recognized_names)}"
        else:
            status_text = "No recognized faces"
        if unknown_count > 0:
            status_text += f" | Unknown: {unknown_count}"
        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        status_text += f" | Time: {now_str}"
        
        # Draw status bar at top
        cv2.rectangle(annotated, (0, 0), (annotated.shape[1], 50), (0, 0, 0), -1)
        cv2.putText(
            annotated,
            status_text,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2,
            cv2.LINE_AA,
        )
        
        # Draw face count at bottom
        total_faces = len(matches)
        face_count_text = f"Total Faces Detected: {total_faces}"
        cv2.putText(
            annotated,
            face_count_text,
            (10, annotated.shape[0] - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )
        
        cv2.imshow("Realtime Attendance - Multi-Face Detection", annotated)
        key = cv2.waitKey(1) & 0xFF
        return key != ord("q")

    def _snapshot_dataset(self) -> List[Tuple[str, float, int]]:
        items: List[Tuple[str, float, int]] = []
        if self._dataset_dir.exists():
            for p in self._dataset_dir.rglob("*"):
                if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png"}:
                    st = p.stat()
                    rel = str(p.relative_to(self._dataset_dir))
                    items.append((rel, st.st_mtime, st.st_size))
        items.sort()
        return items

    def _check_and_reload_known_faces(self) -> None:
        current = self._snapshot_dataset()
        if not self._dataset_signature:
            self._dataset_signature = current
            return
        if current != self._dataset_signature:
            enc = generate_encodings(self._dataset_dir, self.tracker.recognizer)
            save_encodings(enc, self._encodings_path)
            self.tracker.recognizer.load_known_faces(self._encodings_path)
            self._dataset_signature = current
            self._update_roster()
            self.session.ensure_absentees()
            self._write_summary()
            if self.database:
                for pid in self.tracker.known_person_ids():
                    self.database.roster.add(pid)
                self.database.ensure_absentees()
                self.database.save()

    def _update_roster(self) -> None:
        known = set(self.tracker.known_person_ids())
        for pid in sorted(known):
            if pid not in self.session.records:
                self.session.records[pid] = SessionRecord(person_id=pid)

    def _update_live_presence(self) -> None:
        now = time.time()
        events: List[AttendanceEvent] = []
        for pid, rec in self.session.records.items():
            last = self.last_seen.get(pid, 0.0)
            is_present = (now - last) < self._live_absence_window
            previous_status = rec.status
            new_status = "present" if is_present else "absent"
            if previous_status != new_status:
                rec.status = new_status
                ts = datetime.utcnow().replace(tzinfo=timezone.utc).isoformat()
                events.append(
                    AttendanceEvent(
                        person_id=pid,
                        confidence=0.0,
                        timestamp=ts,
                        source_path=f"camera:{self.camera_index}",
                        extra={"status": new_status, "event": "status_change"},
                    )
                )
            if self.database:
                ts = datetime.utcnow().replace(tzinfo=timezone.utc).isoformat()
                self.database.set_live_status(pid, is_present, ts)
        if events:
            self.tracker.repository.save_many(events)
        if self.database:
            self.database.ensure_absentees()
            current_time = time.time()
            if current_time - self._last_db_save >= self._db_save_interval:
                self.database.save()
                self._last_db_save = current_time

    def _persist_evidence(self, frame: np.ndarray, events: Iterable[AttendanceEvent]) -> None:
        if not events:
            return
        evidence_dir = self.tracker.config.evidence_dir
        evidence_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        for event in events:
            filename = f"{timestamp}_{event.person_id.replace(' ', '_')}.jpg"
            target_path = evidence_dir / filename
            cv2.imwrite(str(target_path), frame)
            LOGGER.debug("Saved evidence frame to %s", target_path)

    def _write_summary(self) -> None:
        timestamp = datetime.utcnow().replace(tzinfo=timezone.utc).isoformat()
        self.session.save(self.summary_path, summary_time=timestamp)
        
        # Update database in real-time - ensure absentees and save immediately
        if self.database:
            self.database.ensure_absentees()
            self.database.save()  # Save immediately for real-time updates
    
    def _configure_camera(self, cap: cv2.VideoCapture) -> None:
        """Configure camera settings for optimal clarity and multi-face detection."""
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        cap.set(cv2.CAP_PROP_FPS, 30)
        cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.75)
        cap.set(cv2.CAP_PROP_BRIGHTNESS, 0.5)
        cap.set(cv2.CAP_PROP_CONTRAST, 0.5)
        cap.set(cv2.CAP_PROP_SATURATION, 0.5)
        try:
            cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
        except:
            pass
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        LOGGER.info(f"Camera configured: {width}x{height} @ {fps:.1f} FPS")
    
    def _enhance_frame(self, frame: np.ndarray) -> np.ndarray:
        """Enhance frame quality for better face detection."""
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        enhanced = cv2.merge([l, a, b])
        enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
        kernel = np.array([[-1, -1, -1],
                          [-1,  9, -1],
                          [-1, -1, -1]])
        sharpened = cv2.filter2D(enhanced, -1, kernel)
        result = cv2.addWeighted(enhanced, 0.7, sharpened, 0.3, 0)
        return result
    
    def _clear_session_files(self) -> None:
        """Clear events and summary files for fresh session start."""
        # Clear events file (if using CSV repository)
        if hasattr(self.tracker.repository, 'clear'):
            self.tracker.repository.clear()
            LOGGER.info("Cleared events file for fresh session")
        
        # Clear summary file
        if self.summary_path.exists():
            self.summary_path.unlink()
            LOGGER.info(f"Cleared summary file: {self.summary_path}")
    
    def _get_evidence_path(self, event: AttendanceEvent) -> Optional[str]:
        """Get evidence file path for an event."""
        if not self.save_evidence:
            return None
        evidence_dir = self.tracker.config.evidence_dir
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{event.person_id.replace(' ', '_')}.jpg"
        return str(evidence_dir / filename)

