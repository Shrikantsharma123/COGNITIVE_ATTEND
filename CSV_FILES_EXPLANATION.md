# Understanding the Three CSV Files

## Overview

The system creates **three different CSV files** for different purposes. Here's what each one does:

---

## 1. `attendance_events.csv` - Raw Event Log

### Purpose
**Detailed log of EVERY face detection event** - a record for each time a face is detected.

### Structure
```csv
person_id,confidence,timestamp,source_path,extra
1MV23AI006,0.2446,2025-11-12T20:07:38,camera:0,{'source': 'photo.jpg'}
1MV23AI006,0.1960,2025-11-12T20:08:08,camera:0,{'source': 'photo.jpg'}
1MV23AI006,0.2202,2025-11-12T20:08:38,camera:0,{'source': 'photo.jpg'}
```

### Characteristics
- ✅ **One row per detection** - Every time a face is recognized, a new row is added
- ✅ **Complete history** - Shows all detection events chronologically
- ✅ **Detailed** - Includes confidence score, exact timestamp, source
- ✅ **Raw data** - No aggregation or summarization

### Use Cases
- Debugging recognition issues
- Analyzing detection patterns
- Tracking how many times someone was detected
- Detailed audit trail

### Example
If person "John" is detected 7 times during a session, you'll see **7 rows** for John.

---

## 2. `attendance_summary.csv` - Session Summary

### Purpose
**One row per person** showing their final status for the current session.

### Structure
```csv
Unique ID,Status,Timestamp,First Seen,Last Seen,Confidence
1MV23AI006,Present,2025-11-12T20:13:04,2025-11-12T20:07:38,2025-11-12T20:13:04,0.3433
1MV23AI048,Absent,2025-11-12T20:13:32,,,
```

### Characteristics
- ✅ **One row per person** - Each person appears only once
- ✅ **Session-based** - Shows status for current session only
- ✅ **Present/Absent** - Final status (present if detected, absent if not)
- ✅ **Summary data** - First seen, last seen, best confidence

### Use Cases
- Quick overview of who was present/absent
- Session reports
- Simple attendance checking

### Example
If person "John" is detected 7 times, you'll see **1 row** for John showing:
- Status: Present
- First Seen: First detection time
- Last Seen: Last detection time
- Confidence: Best confidence score

---

## 3. `attendance_database.csv` - Comprehensive Database

### Purpose
**Complete attendance database** with historical records, detailed tracking, and date-based organization.

### Structure
```csv
Person ID,Date,Status,Check-In Time,Check-Out Time,First Seen,Last Seen,Total Detections,Avg Confidence,Max Confidence,Session,Evidence Count,Notes
1MV23AI006,2025-11-12,Present,2025-11-12T20:07:38,2025-11-12T20:13:04,2025-11-12T20:07:38,2025-11-12T20:13:04,7,0.2120,0.3433,default,7,
1MV23AI048,2025-11-12,Absent,2025-11-12T20:13:32,2025-11-12T20:13:32,,,,,default,0,
```

### Characteristics
- ✅ **Date-based** - One row per person per day
- ✅ **Historical** - Maintains records across multiple days
- ✅ **Comprehensive** - Most detailed information
- ✅ **Aggregated** - Total detections, average confidence, etc.
- ✅ **Check-in/out** - Tracks arrival and departure times

### Use Cases
- Long-term attendance tracking
- Daily attendance reports
- Historical analysis
- Complete attendance records
- Export to other systems

### Example
If person "John" is detected 7 times on Nov 12, you'll see **1 row** for John on Nov 12 showing:
- Total Detections: 7
- Avg Confidence: 0.2120
- Max Confidence: 0.3433
- Check-In: First detection
- Check-Out: Last detection

---

## Comparison Table

| Feature | attendance_events.csv | attendance_summary.csv | attendance_database.csv |
|---------|----------------------|----------------------|----------------------|
| **Granularity** | Every detection | One per person | One per person per day |
| **Rows per person** | Multiple (one per detection) | One (per session) | One (per day) |
| **Time scope** | All events | Current session | All days |
| **Detail level** | High (raw events) | Medium (summary) | High (aggregated) |
| **Purpose** | Event log | Quick summary | Complete database |
| **Updates** | Every detection | End of session | Real-time + end of session |
| **Historical** | Yes (all events) | No (session only) | Yes (all days) |

---

## Real-World Example

### Scenario
John is detected 7 times during a session on Nov 12, 2025:
- 20:07:38 - First detection (confidence: 0.24)
- 20:08:08 - Second detection (confidence: 0.20)
- 20:08:38 - Third detection (confidence: 0.22)
- 20:11:33 - Fourth detection (confidence: 0.22)
- 20:12:04 - Fifth detection (confidence: 0.12)
- 20:12:34 - Sixth detection (confidence: 0.13)
- 20:13:04 - Seventh detection (confidence: 0.34)

### attendance_events.csv
**7 rows** - One for each detection:
```csv
1MV23AI006,0.2446,2025-11-12T20:07:38,camera:0,...
1MV23AI006,0.1960,2025-11-12T20:08:08,camera:0,...
1MV23AI006,0.2202,2025-11-12T20:08:38,camera:0,...
... (4 more rows)
```

### attendance_summary.csv
**1 row** - Summary for the session:
```csv
1MV23AI006,Present,2025-11-12T20:13:04,2025-11-12T20:07:38,2025-11-12T20:13:04,0.3433
```

### attendance_database.csv
**1 row** - Complete record for Nov 12:
```csv
1MV23AI006,2025-11-12,Present,2025-11-12T20:07:38,2025-11-12T20:13:04,2025-11-12T20:07:38,2025-11-12T20:13:04,7,0.2120,0.3433,default,7,
```

---

## Which File to Use?

### Use `attendance_events.csv` when:
- You need to see every single detection
- Debugging recognition issues
- Analyzing detection frequency
- Detailed audit trail needed

### Use `attendance_summary.csv` when:
- Quick check of who was present/absent
- Session reports
- Simple attendance list
- Current session only

### Use `attendance_database.csv` when:
- Long-term attendance tracking
- Historical analysis
- Daily attendance reports
- Complete attendance records
- Exporting to other systems
- **This is the main database file**

---

## File Locations

All files are saved in the `data/` directory:
```
data/
├── attendance_events.csv      ← Raw event log
├── attendance_summary.csv     ← Session summary
└── attendance_database.csv   ← Comprehensive database (MAIN FILE)
```

---

## Summary

- **events.csv** = Every detection event (detailed log)
- **summary.csv** = One row per person per session (quick overview)
- **database.csv** = One row per person per day (complete database) ⭐ **Main file**

The **attendance_database.csv** is the most comprehensive and is recommended for most use cases!


