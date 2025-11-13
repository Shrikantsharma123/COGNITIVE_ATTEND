# Real-Time Database Updates - No Past Data

## What Was Changed

The database system has been updated to:
1. ✅ **Start fresh each session** - Today's records are cleared when camera starts
2. ✅ **Update in real-time** - Database saves immediately when faces are detected
3. ✅ **No past data shown** - Only current session data is displayed

## How It Works

### 1. Fresh Session Start

When you start the camera:
- Today's records are **automatically cleared**
- Previous session data for today is **not loaded**
- System starts with a **clean slate** for today

### 2. Real-Time Updates

During camera operation:
- When a face is detected → Database updates **immediately**
- Database saves **instantly** after each detection
- Also saves every **2 seconds** to ensure consistency
- You can view the database anytime and see **current status**

### 3. No Past Data

- Historical records (previous days) are **preserved**
- Today's records from previous sessions are **not shown**
- Only **current session** data is visible

## Usage

### Run the System

```bash
python -m src.main --realtime --display --summary data/attendance_summary.csv
```

**What happens:**
1. Camera starts
2. Today's records are cleared (fresh start)
3. Faces detected → Database updates immediately
4. Database saves in real-time
5. View database anytime → See only current session

### View Real-Time Database

While the camera is running, you can check the database:

```bash
# In another terminal
python view_database.py --today
```

You'll see:
- Only current session data
- Real-time updates as faces are detected
- No past session data for today

## Technical Details

### Database Initialization

```python
# Skips loading today's records
database = AttendanceDatabase(path, roster=roster, skip_today=True)
```

### Session Start

```python
# Clears today's records
database.clear_today()
```

### Real-Time Updates

```python
# Updates immediately after detection
database.mark_present(person_id, timestamp, confidence)
database.save()  # Saves instantly
```

### Periodic Saves

- Saves immediately after each face detection
- Also saves every 2 seconds for consistency
- Ensures database is always up-to-date

## Benefits

✅ **Fresh Start** - Each session starts clean
✅ **Real-Time** - Updates happen instantly
✅ **Current Data Only** - No confusion with past sessions
✅ **Always Accurate** - Database reflects current status
✅ **Historical Preserved** - Previous days' data is kept

## Example Workflow

1. **Start System:**
   ```bash
   python -m src.main --realtime --display
   ```
   - Today's records cleared
   - Fresh session started

2. **Faces Detected:**
   - Person A detected → Marked PRESENT → Database saved
   - Person B detected → Marked PRESENT → Database saved
   - Person C not detected → Will be marked ABSENT at end

3. **Check Database (while running):**
   ```bash
   python view_database.py --today
   ```
   - Shows: Person A (Present), Person B (Present), Person C (Absent)
   - Updates in real-time

4. **Stop System (press 'q'):**
   - Final absent marking
   - Database finalized
   - Ready for next session

5. **Next Session:**
   - Today's records cleared again
   - Fresh start
   - Only new session data shown

## Database File Structure

The database maintains:
- **Historical records** (previous days) - Preserved
- **Today's records** - Cleared at session start, updated in real-time

When you view the database:
- Previous days: Full history
- Today: Only current session data

## Notes

- Database saves are optimized (not too frequent, but real-time)
- Historical data is never lost
- Each camera session is independent
- Multiple sessions per day will overwrite previous session's data for today
- Previous days' data is always preserved


