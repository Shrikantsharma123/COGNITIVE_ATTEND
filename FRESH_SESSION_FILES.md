# Fresh Session Files - Automatic Clearing

## What Changed

The system now **automatically clears** `attendance_events.csv` and `attendance_summary.csv` every time the camera opens, ensuring each session starts fresh.

## How It Works

### When Camera Opens

Every time you run:
```bash
python -m src.main --realtime --display
```

The system automatically:

1. ✅ **Clears `attendance_events.csv`** - Removes all previous detection events
2. ✅ **Clears `attendance_summary.csv`** - Removes previous session summary
3. ✅ **Clears today's records in database** - Resets today's attendance (database preserves history)

### Files Cleared

| File | What Happens | When |
|------|--------------|------|
| `attendance_events.csv` | Deleted and recreated | Camera opens |
| `attendance_summary.csv` | Deleted and recreated | Camera opens |
| `attendance_database.csv` | Today's records cleared | Camera opens |

## Benefits

✅ **Fresh Start** - Each session starts with clean files
✅ **No Old Data** - Previous session data doesn't mix with new session
✅ **Consistent** - Same behavior every time camera opens
✅ **Automatic** - No manual cleanup needed

## What Gets Preserved

- ✅ **Historical Database Records** - Previous days' data in `attendance_database.csv` is preserved
- ✅ **Evidence Images** - Photos in `data/evidence/` are kept
- ✅ **Known Faces** - Face encodings in `models/encodings.json` are kept

## What Gets Cleared

- ❌ **Events File** - All previous detection events deleted
- ❌ **Summary File** - Previous session summary deleted
- ❌ **Today's Database Records** - Only today's records cleared (yesterday's data preserved)

## Example Workflow

### Session 1 (Morning)
```bash
python -m src.main --realtime --display
```
- Events file cleared
- Summary file cleared
- Today's database records cleared
- Camera opens
- Detections recorded to fresh files

### Session 2 (Afternoon - Same Day)
```bash
python -m src.main --realtime --display
```
- Events file cleared again (fresh start)
- Summary file cleared again (fresh start)
- Today's database records cleared (morning session data removed)
- Camera opens
- New detections recorded

### Session 3 (Next Day)
```bash
python -m src.main --realtime --display
```
- Events file cleared
- Summary file cleared
- Today's database records cleared (yesterday's data preserved)
- Camera opens
- New day's detections recorded

## Technical Details

### Clearing Mechanism

**In `realtime.py`:**
```python
def _clear_session_files(self):
    # Clear events file
    if hasattr(self.tracker.repository, 'clear'):
        self.tracker.repository.clear()
    
    # Clear summary file
    if self.summary_path.exists():
        self.summary_path.unlink()
```

**In `storage.py`:**
```python
def clear(self):
    """Clear all events from CSV file."""
    if self.csv_path.exists():
        self.csv_path.unlink()
```

### When Clearing Happens

1. **Before camera opens** - Files cleared in `main.py`
2. **When camera opens** - Files cleared again in `realtime.py` (double-check)
3. **Database cleared** - Today's records cleared when camera opens

## Log Messages

When files are cleared, you'll see:
```
INFO: Cleared events file: data/attendance_events.csv
INFO: Cleared summary file: data/attendance_summary.csv
INFO: Starting fresh session - today's records cleared
```

## Notes

- Files are cleared **before** camera opens (ensures clean start)
- If camera fails to open, files are still cleared
- Database preserves historical data (only today cleared)
- Evidence images are never deleted automatically

## Summary

✅ **Every camera session = Fresh files**
✅ **No manual cleanup needed**
✅ **Automatic and consistent**
✅ **Historical data preserved in database**


