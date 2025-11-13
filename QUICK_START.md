# Quick Start - Cognitive Attendance System

## ✅ Current Status

You already have:
- ✅ Face encodings built (`models/encodings.json`)
- ✅ Known faces dataset (`data/known_faces/`)
- ✅ Previous attendance records

## 🚀 Next Steps

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

**This will install:**
- PyTorch (~2GB download)
- facenet-pytorch
- OpenCV, NumPy, Pandas, etc.

⏱️ **Time:** 10-15 minutes (depending on internet speed)

### Step 2: Run Real-time Attendance System

```bash
python -m src.main --realtime --camera-index 0 --display --summary data/attendance_summary.csv
```

**What this does:**
- Opens your webcam
- Detects and recognizes faces in real-time
- Logs attendance to CSV
- Shows live video with bounding boxes
- Press `q` to quit

### Step 3: Check Results

After running, check:
- `data/attendance_summary.csv` - Who was present/absent
- `data/attendance_events.csv` - Detailed event log
- `data/evidence/` - Snapshots of detected faces

## 📋 Common Commands

### Build Encodings (if you add new faces)
```bash
python -m src.build_encodings --dataset-dir data/known_faces --output-path models/encodings.json
```

### Run with Custom Settings
```bash
# Different camera
python -m src.main --realtime --camera-index 1 --display

# With YOLO crowd detection
python -m src.main --realtime --enable-yolo --display

# Process images instead of webcam
python -m src.main --input-dir data/samples --summary data/attendance_summary.csv
```

## 🔧 Troubleshooting

### Dependencies Not Installed?
```bash
pip install -r requirements.txt
```

### Camera Not Working?
- Try: `--camera-index 1` or `--camera-index 2`
- Close other apps using camera
- Check Windows Privacy Settings → Camera

### Module Not Found?
- Make sure you're in the `cogitnitive-attedeance` folder
- Activate virtual environment if using one: `.\.venv\Scripts\Activate.ps1`

## 📖 Full Documentation

See `SETUP_GUIDE.md` for detailed instructions.


