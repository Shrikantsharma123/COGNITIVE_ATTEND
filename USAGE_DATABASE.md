# How to Use the Enhanced Attendance Database

## Quick Start

### 1. Run the Attendance System

```bash
python -m src.main --realtime --display --summary data/attendance_summary.csv
```

The system will automatically:
- ✅ Detect faces from camera
- ✅ Mark people as **PRESENT** when detected
- ✅ Mark people as **ABSENT** if not detected
- ✅ Save to `data/attendance_database.csv`

### 2. View the Database

**View today's attendance:**
```bash
python view_database.py --today
```

**View specific date:**
```bash
python view_database.py --date 2025-11-13
```

**View statistics:**
```bash
python view_database.py --stats
```

**View all records:**
```bash
python view_database.py --all
```

## How It Works

### Automatic Present/Absent Marking

1. **When a face is detected:**
   - Person is automatically marked as **PRESENT**
   - Check-in time is recorded
   - Detection count increases
   - Confidence scores are tracked

2. **When session ends:**
   - All people NOT detected are marked as **ABSENT**
   - Complete records are saved to database

### Database Structure

The database CSV contains:
- **Person ID** - Who
- **Date** - When
- **Status** - Present or Absent
- **Check-In/Out Times** - When detected
- **Total Detections** - How many times
- **Confidence Scores** - Recognition accuracy
- **Evidence Count** - Number of images saved

## Example Workflow

```bash
# Step 1: Start attendance system
python -m src.main --realtime --display

# Step 2: Let it run (faces are detected automatically)
# Press 'q' to stop

# Step 3: View results
python view_database.py --today
```

## Output Example

```
================================================================================
Attendance for 2025-11-13
================================================================================

Summary: 1 Present, 1 Absent, 2 Total

Person ID    Status   Check-In Time                    Check-Out Time                   First Seen                        Last Seen                         Total Detections  Avg Confidence  Max Confidence  Session  Evidence Count  Notes
1MV23AI006   Present  2025-11-13T10:30:45+00:00        2025-11-13T16:45:12+00:00        2025-11-13T10:30:45+00:00          2025-11-13T16:45:12+00:00          15                 0.9234           0.9876           default  15               
1MV23AI048   Absent   2025-11-13T10:30:45+00:00        2025-11-13T10:30:45+00:00                                                                                                 default  0                
```

## Key Features

✅ **Fully Automatic** - No manual marking needed
✅ **Real-time Updates** - Status updates as faces are detected
✅ **Historical Tracking** - Maintains records across multiple days
✅ **Complete Records** - Tracks check-in/out, confidence, evidence
✅ **Easy Analysis** - CSV format works with Excel, pandas, etc.

## Tips

- The database is saved automatically during the session
- Press 'q' to quit and finalize absent marking
- Each day gets separate records
- Evidence images are saved in `data/evidence/`
- Open CSV in Excel for better viewing


