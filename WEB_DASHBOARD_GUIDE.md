# Web Dashboard Guide - Teacher Portal

## Overview

A beautiful web-based dashboard for teachers to view and manage student attendance in real-time.

## Features

✅ **Real-time Attendance View** - See who's present/absent instantly
✅ **Statistics Dashboard** - Quick overview with visual cards
✅ **Date Selection** - View attendance for any date
✅ **Auto-refresh** - Updates every 5 seconds
✅ **Beautiful UI** - Modern, responsive design
✅ **Student Details** - Check-in/out times, confidence scores, detection counts

## Installation

### Step 1: Install Flask

```bash
pip install flask
```

Or install all requirements:
```bash
pip install -r requirements.txt
```

### Step 2: Run the Web Server

```bash
python web_app.py
```

You'll see:
```
============================================================
Attendance Dashboard Server
============================================================
Database: C:\Users\ASUS\mini\cogitnitive-attedeance\data\attendance_database.csv
Access dashboard at: http://localhost:5000
============================================================
```

### Step 3: Open in Browser

Open your web browser and go to:
```
http://localhost:5000
```

## Dashboard Features

### 1. Statistics Cards

Four cards showing:
- **Present** - Number of students present (green)
- **Absent** - Number of students absent (red)
- **Total Students** - Total number of students (blue)
- **Attendance Rate** - Percentage of students present (orange)

### 2. Controls

- **🔄 Refresh** - Manually refresh today's attendance
- **📅 View History** - View attendance history
- **📆 Date Picker** - Select any date to view attendance
- **Load Date** - Load attendance for selected date

### 3. Attendance Table

Shows detailed information for each student:
- **Student ID** - Person identifier
- **Status** - Present (green badge) or Absent (red badge)
- **Check-In** - First detection time
- **Check-Out** - Last detection time
- **First Seen** - First detection timestamp
- **Last Seen** - Last detection timestamp
- **Detections** - Total number of times detected
- **Confidence** - Average confidence score

## API Endpoints

The dashboard uses these API endpoints:

### Get Today's Attendance
```
GET /api/attendance/today
```

### Get Specific Date
```
GET /api/attendance/date/2025-11-13
```

### Get History
```
GET /api/attendance/history
```

### Get Statistics
```
GET /api/statistics
```

### Get Students List
```
GET /api/students
```

### Get Recent Events
```
GET /api/attendance/events
```

## Usage Workflow

### 1. Start Attendance System

In one terminal, run the face recognition system:
```bash
python -m src.main --realtime --display --summary data/attendance_summary.csv
```

### 2. Start Web Dashboard

In another terminal, run the web server:
```bash
python web_app.py
```

### 3. View Dashboard

Open browser: `http://localhost:5000`

### 4. Monitor Attendance

- Dashboard auto-refreshes every 5 seconds
- See real-time updates as students are detected
- View statistics and detailed records

## Dashboard Screenshots

### Main View
- Statistics cards at the top
- Controls in the middle
- Detailed attendance table at the bottom

### Features
- **Responsive Design** - Works on desktop, tablet, and mobile
- **Auto-refresh** - Updates automatically every 5 seconds
- **Date Selection** - View any date's attendance
- **Color-coded** - Green for present, red for absent

## Connecting to Your Code

The web dashboard automatically connects to:
- `data/attendance_database.csv` - Main database
- `data/attendance_events.csv` - Event log
- `data/attendance_summary.csv` - Session summary

No additional configuration needed! Just run both:
1. Face recognition system (camera)
2. Web dashboard (server)

## Customization

### Change Port

Edit `web_app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5000)  # Change 5000 to your port
```

### Change Auto-refresh Interval

Edit `dashboard.html`:
```javascript
setInterval(loadToday, 5000);  // Change 5000 (5 seconds) to your interval
```

### Change Colors

Edit the CSS in `dashboard.html`:
```css
.stat-card.present {
    border-left: 5px solid #4CAF50;  /* Change color */
}
```

## Troubleshooting

### Dashboard Not Loading
- Check if Flask is installed: `pip install flask`
- Check if server is running: Look for "Running on http://..."
- Check browser console for errors

### No Data Showing
- Ensure attendance system has been run at least once
- Check if `attendance_database.csv` exists
- Verify database has records

### Connection Error
- Make sure web server is running
- Check if port 5000 is available
- Try accessing `http://localhost:5000` directly

## Security Notes

⚠️ **For Production Use:**
- Change `debug=True` to `debug=False`
- Add authentication/authorization
- Use HTTPS
- Restrict access to local network or add login

## Next Steps

1. ✅ Run attendance system
2. ✅ Start web dashboard
3. ✅ View in browser
4. ✅ Monitor attendance in real-time

Enjoy your attendance dashboard! 🎉


