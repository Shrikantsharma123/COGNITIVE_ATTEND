"""
Web dashboard for attendance system.
Flask-based web application for teachers to view and manage attendance.
"""

from flask import Flask, render_template, jsonify, request, Response
from pathlib import Path
import pandas as pd
from datetime import datetime, date
import json
import time

from src.database import AttendanceDatabase

app = Flask(__name__)

# Paths
BASE_DIR = Path(__file__).parent
DATABASE_PATH = BASE_DIR / "data" / "attendance_database.csv"
EVENTS_PATH = BASE_DIR / "data" / "attendance_events.csv"
SUMMARY_PATH = BASE_DIR / "data" / "attendance_summary.csv"


@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('dashboard.html')


@app.route('/api/attendance/today')
def get_today_attendance():
    """Get today's attendance records."""
    try:
        db = AttendanceDatabase(DATABASE_PATH, skip_today=False)
        today = datetime.now().date().isoformat()
        records = db.get_date_summary(today)
        
        data = []
        for record in records:
            data.append({
                'person_id': record.person_id,
                'status': record.status.capitalize(),
                'check_in': record.check_in_time or '',
                'check_out': record.check_out_time or '',
                'first_seen': record.first_seen or '',
                'last_seen': record.last_seen or '',
                'total_detections': record.total_detections,
                'avg_confidence': f"{record.confidence_avg:.2f}" if record.confidence_avg else '',
                'max_confidence': f"{record.confidence_max:.2f}" if record.confidence_max else '',
            })
        
        stats = db.get_statistics(today)
        return jsonify({
            'success': True,
            'date': today,
            'records': data,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/attendance/date/<date_str>')
def get_date_attendance(date_str):
    """Get attendance for a specific date."""
    try:
        db = AttendanceDatabase(DATABASE_PATH, skip_today=False)
        records = db.get_date_summary(date_str)
        
        data = []
        for record in records:
            data.append({
                'person_id': record.person_id,
                'status': record.status.capitalize(),
                'check_in': record.check_in_time or '',
                'check_out': record.check_out_time or '',
                'first_seen': record.first_seen or '',
                'last_seen': record.last_seen or '',
                'total_detections': record.total_detections,
                'avg_confidence': f"{record.confidence_avg:.2f}" if record.confidence_avg else '',
                'max_confidence': f"{record.confidence_max:.2f}" if record.confidence_max else '',
            })
        
        stats = db.get_statistics(date_str)
        return jsonify({
            'success': True,
            'date': date_str,
            'records': data,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/attendance/history')
def get_attendance_history():
    """Get attendance history (all dates)."""
    try:
        if not DATABASE_PATH.exists():
            return jsonify({'success': True, 'dates': [], 'records': {}})
        
        df = pd.read_csv(DATABASE_PATH)
        if df.empty:
            return jsonify({'success': True, 'dates': [], 'records': {}})
        
        # Get unique dates
        dates = sorted(df['Date'].unique(), reverse=True)
        
        # Group by date
        records_by_date = {}
        for date_val in dates:
            date_df = df[df['Date'] == date_val]
            records_by_date[date_val] = date_df.to_dict('records')
        
        return jsonify({
            'success': True,
            'dates': dates,
            'records': records_by_date
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/attendance/events')
def get_recent_events():
    """Get recent attendance events."""
    try:
        if not EVENTS_PATH.exists():
            return jsonify({'success': True, 'events': []})
        
        df = pd.read_csv(EVENTS_PATH)
        if df.empty:
            return jsonify({'success': True, 'events': []})
        
        # Get last 50 events
        recent = df.tail(50).to_dict('records')
        return jsonify({
            'success': True,
            'events': recent
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/statistics')
def get_statistics():
    """Get overall statistics."""
    try:
        db = AttendanceDatabase(DATABASE_PATH, skip_today=False)
        today = datetime.now().date().isoformat()
        stats = db.get_statistics(today)
        
        # Get total students from roster
        total_students = len(db.roster) if db.roster else 0
        
        return jsonify({
            'success': True,
            'today': {
                'date': today,
                'present': stats['present'],
                'absent': stats['absent'],
                'total': stats['total'],
                'attendance_rate': (stats['present'] / stats['total'] * 100) if stats['total'] > 0 else 0
            },
            'total_students': total_students
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/students')
def get_students():
    """Get list of all students."""
    try:
        db = AttendanceDatabase(DATABASE_PATH, skip_today=False)
        students = sorted(list(db.roster)) if db.roster else []
        
        return jsonify({
            'success': True,
            'students': students,
            'total': len(students)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/stream/today')
def stream_today():
    def generator():
        while True:
            try:
                db = AttendanceDatabase(DATABASE_PATH, skip_today=False)
                today = datetime.now().date().isoformat()
                records = db.get_date_summary(today)
                stats = db.get_statistics(today)
                payload_records = []
                for r in records:
                    payload_records.append({
                        'person_id': r.person_id,
                        'status': r.status.capitalize(),
                        'check_in': r.check_in_time or '',
                        'check_out': r.check_out_time or '',
                        'first_seen': r.first_seen or '',
                        'last_seen': r.last_seen or '',
                        'total_detections': r.total_detections,
                        'avg_confidence': f"{r.confidence_avg:.2f}" if r.confidence_avg else '',
                    })
                data = json.dumps({'date': today, 'statistics': stats, 'records': payload_records})
                yield f"data: {data}\n\n"
            except Exception as e:
                err = json.dumps({'success': False, 'error': str(e)})
                yield f"data: {err}\n\n"
            time.sleep(1)
    headers = {'Cache-Control': 'no-cache', 'Content-Type': 'text/event-stream'}
    return Response(generator(), headers=headers)


@app.route('/stream/events')
def stream_events():
    def generator():
        last_count = 0
        while True:
            try:
                if EVENTS_PATH.exists():
                    df = pd.read_csv(EVENTS_PATH)
                    recent = df.tail(20).to_dict('records') if not df.empty else []
                else:
                    recent = []
                data = json.dumps({'events': recent})
                yield f"data: {data}\n\n"
            except Exception as e:
                err = json.dumps({'success': False, 'error': str(e)})
                yield f"data: {err}\n\n"
            time.sleep(2)
    headers = {'Cache-Control': 'no-cache', 'Content-Type': 'text/event-stream'}
    return Response(generator(), headers=headers)


if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    templates_dir = BASE_DIR / 'templates'
    templates_dir.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("Attendance Dashboard Server")
    print("=" * 60)
    print(f"Database: {DATABASE_PATH}")
    print(f"Access dashboard at: http://localhost:5000")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)


