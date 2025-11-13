# Enhanced Attendance Database Guide

## Overview

The system now includes a comprehensive CSV database that automatically tracks attendance with present/absent status. The database maintains historical records and provides detailed information about each person's attendance.

## Features

✅ **Automatic Present/Absent Marking**
- People are automatically marked as **present** when their face is detected
- People are automatically marked as **absent** if not detected during the session
- Status updates in real-time as the camera detects faces

✅ **Comprehensive Tracking**
- Date-based records (tracks attendance per day)
- Check-in and check-out times
- First seen and last seen timestamps
- Total number of detections
- Average and maximum confidence scores
- Evidence file tracking

✅ **Historical Records**
- Maintains attendance history across multiple days
- Can query attendance for any date
- Automatic roster management

## Database Structure

The database CSV file contains the following columns:

| Column | Description |
|--------|-------------|
| **Person ID** | Unique identifier for the person |
| **Date** | Date in YYYY-MM-DD format |
| **Status** | "Present" or "Absent" |
| **Check-In Time** | First detection timestamp (ISO format) |
| **Check-Out Time** | Last detection timestamp (ISO format) |
| **First Seen** | First detection time |
| **Last Seen** | Last detection time |
| **Total Detections** | Number of times person was detected |
| **Avg Confidence** | Average confidence score across all detections |
| **Max Confidence** | Highest confidence score |
| **Session** | Session type (morning/afternoon/evening/default) |
| **Evidence Count** | Number of evidence images saved |
| **Notes** | Additional notes (currently empty) |

## How It Works

### 1. During Real-time Detection

When the system runs:
1. Camera captures frames continuously
2. Faces are detected and recognized
3. For each recognized person:
   - Status is set to **"Present"**
   - Check-in time is recorded (first detection)
   - Check-out time is updated (last detection)
   - Detection count increases
   - Confidence scores are tracked
   - Evidence images are saved

### 2. Automatic Absent Marking

At the end of the session:
- All people in the roster who were NOT detected are marked as **"Absent"**
- The database is saved with complete attendance records

### 3. Daily Records

- Each day gets its own set of records
- Previous days' records are preserved
- You can track attendance history over time

## Usage

### Basic Usage (Database Enabled by Default)

```bash
python -m src.main --realtime --display --summary data/attendance_summary.csv
```

This will automatically:
- Create/update `data/attendance_database.csv`
- Mark people as present when detected
- Mark people as absent if not detected
- Save comprehensive records

### Custom Database Path

```bash
python -m src.main --realtime --display --database data/my_attendance_db.csv
```

### Disable Database (Use Old System)

```bash
python -m src.main --realtime --display --no-use-database
```

## Output Files

After running, you'll have:

1. **`attendance_database.csv`** - Comprehensive database with all records
2. **`attendance_summary.csv`** - Session summary (legacy format)
3. **`attendance_events.csv`** - Detailed event log
4. **`data/evidence/`** - Evidence images

## Example Database Record

```csv
Person ID,Date,Status,Check-In Time,Check-Out Time,First Seen,Last Seen,Total Detections,Avg Confidence,Max Confidence,Session,Evidence Count,Notes
1MV23AI006,2025-11-13,Present,2025-11-13T10:30:45+00:00,2025-11-13T16:45:12+00:00,2025-11-13T10:30:45+00:00,2025-11-13T16:45:12+00:00,15,0.9234,0.9876,default,15,
1MV23AI048,2025-11-13,Absent,2025-11-13T10:30:45+00:00,2025-11-13T10:30:45+00:00,,,,,default,0,
```

## Viewing the Database

### Using Python/Pandas

```python
import pandas as pd

# Load database
df = pd.read_csv('data/attendance_database.csv')

# View today's attendance
today = pd.Timestamp.now().date().isoformat()
today_df = df[df['Date'] == today]
print(today_df)

# Statistics
present = len(today_df[today_df['Status'] == 'Present'])
absent = len(today_df[today_df['Status'] == 'Absent'])
print(f"Present: {present}, Absent: {absent}")
```

### Using Excel/Spreadsheet

Simply open `attendance_database.csv` in Excel or any spreadsheet application. The file is formatted for easy viewing and analysis.

## Querying Attendance

### Get Today's Attendance

```python
from src.database import AttendanceDatabase
from pathlib import Path

db = AttendanceDatabase(Path("data/attendance_database.csv"))
today_records = db.get_today_summary()
for record in today_records:
    print(f"{record.person_id}: {record.status}")
```

### Get Specific Date

```python
records = db.get_date_summary("2025-11-13")
for record in records:
    print(f"{record.person_id}: {record.status} at {record.check_in_time}")
```

### Get Statistics

```python
stats = db.get_statistics("2025-11-13")
print(f"Present: {stats['present']}, Absent: {stats['absent']}, Total: {stats['total']}")
```

## Benefits

1. **Automatic Tracking** - No manual marking needed
2. **Historical Records** - Track attendance over time
3. **Detailed Information** - Check-in/out times, confidence scores
4. **Evidence Linking** - Connect records to evidence images
5. **Easy Analysis** - CSV format works with Excel, pandas, etc.
6. **Reliable** - Automatic absent marking ensures complete records

## Tips

- The database is saved periodically during the session
- Final absent marking happens when you press 'q' to quit
- Each day's records are separate (date-based)
- The roster is automatically maintained from known faces
- Evidence images are linked to database records


