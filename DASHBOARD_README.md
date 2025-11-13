# 📊 Attendance Dashboard - Teacher Portal

A beautiful, real-time web dashboard for teachers to view and manage student attendance.

## ✨ Features

- 📈 **Real-time Statistics** - Live attendance statistics
- 📋 **Detailed Records** - Complete student attendance information
- 📅 **Date Selection** - View attendance for any date
- 🔄 **Auto-refresh** - Updates every 5 seconds automatically
- 🎨 **Beautiful UI** - Modern, responsive design
- 📱 **Mobile Friendly** - Works on all devices

## 🚀 Quick Start

### 1. Install Flask
```bash
pip install flask
```

### 2. Start Dashboard
```bash
python web_app.py
```

### 3. Open Browser
Navigate to: **http://localhost:5000**

## 📖 Complete Setup

### Installation

1. **Install Flask:**
   ```bash
   pip install flask
   ```
   
   Or install all requirements:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the Dashboard:**
   ```bash
   python web_app.py
   ```

3. **Access Dashboard:**
   - Open browser
   - Go to: `http://localhost:5000`

## 🎯 Usage

### Running Both Systems

**Terminal 1 - Face Recognition:**
```bash
python -m src.main --realtime --display --summary data/attendance_summary.csv
```

**Terminal 2 - Web Dashboard:**
```bash
python web_app.py
```

**Browser:**
- Open: `http://localhost:5000`
- Dashboard auto-updates every 5 seconds

## 📊 Dashboard Components

### 1. Statistics Cards
- **Present** (Green) - Number of students present
- **Absent** (Red) - Number of students absent  
- **Total Students** (Blue) - Total number of students
- **Attendance Rate** (Orange) - Percentage present

### 2. Controls
- **🔄 Refresh** - Manually refresh data
- **📅 View History** - View attendance history
- **📆 Date Picker** - Select date to view
- **Load Date** - Load selected date's attendance

### 3. Attendance Table
Shows for each student:
- Student ID
- Status (Present/Absent with color badges)
- Check-In Time
- Check-Out Time
- First Seen
- Last Seen
- Total Detections
- Average Confidence

## 🔌 API Endpoints

The dashboard uses these REST API endpoints:

| Endpoint | Description |
|----------|-------------|
| `GET /api/attendance/today` | Get today's attendance |
| `GET /api/attendance/date/<date>` | Get specific date's attendance |
| `GET /api/attendance/history` | Get all attendance history |
| `GET /api/statistics` | Get overall statistics |
| `GET /api/students` | Get list of all students |
| `GET /api/attendance/events` | Get recent events |

## 🎨 Features

### Real-time Updates
- Dashboard automatically refreshes every 5 seconds
- No need to manually reload
- See attendance updates as they happen

### Date Selection
- Select any date from the date picker
- View historical attendance records
- Compare attendance across days

### Visual Indicators
- **Green Badge** = Present
- **Red Badge** = Absent
- **Color-coded Cards** = Easy statistics
- **Hover Effects** = Interactive UI

## 📁 File Structure

```
cogitnitive-attedeance/
├── web_app.py              # Flask web server
├── templates/
│   └── dashboard.html     # Dashboard UI
├── data/
│   ├── attendance_database.csv  # Main database (connected)
│   ├── attendance_events.csv    # Events log (connected)
│   └── attendance_summary.csv   # Summary (connected)
└── start_dashboard.bat    # Quick start script
```

## 🔗 Connection to Your Code

The dashboard **automatically connects** to your existing attendance system:

- ✅ Reads from `attendance_database.csv`
- ✅ Reads from `attendance_events.csv`
- ✅ Reads from `attendance_summary.csv`
- ✅ No additional configuration needed
- ✅ Works with your existing face recognition system

## 🛠️ Customization

### Change Port
Edit `web_app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5000)  # Change port number
```

### Change Refresh Rate
Edit `templates/dashboard.html`:
```javascript
setInterval(loadToday, 5000);  // Change 5000 (milliseconds)
```

### Change Colors
Edit CSS in `templates/dashboard.html`:
```css
.stat-card.present {
    border-left: 5px solid #4CAF50;  /* Your color */
}
```

## 🐛 Troubleshooting

### Dashboard Not Loading
- ✅ Check Flask is installed: `pip install flask`
- ✅ Check server is running (look for "Running on...")
- ✅ Check browser console for errors

### No Data Showing
- ✅ Ensure attendance system has been run
- ✅ Check if CSV files exist in `data/` folder
- ✅ Verify database has records

### Connection Error
- ✅ Make sure web server is running
- ✅ Check port 5000 is available
- ✅ Try `http://localhost:5000` directly

## 🔒 Security Notes

For production use:
- Change `debug=False` in `web_app.py`
- Add authentication/login system
- Use HTTPS
- Restrict network access

## 📱 Mobile Access

The dashboard is fully responsive and works on:
- 💻 Desktop computers
- 📱 Mobile phones
- 📱 Tablets

Access from any device on your network:
```
http://YOUR_IP_ADDRESS:5000
```

## 🎉 Summary

**What You Get:**
- ✅ Beautiful web dashboard
- ✅ Real-time attendance monitoring
- ✅ Easy-to-use interface
- ✅ Automatic updates
- ✅ Historical data viewing
- ✅ Mobile-friendly design

**Just Run:**
```bash
python web_app.py
```

**Then Open:**
```
http://localhost:5000
```

Enjoy your attendance dashboard! 🚀


