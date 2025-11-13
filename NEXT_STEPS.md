# Next Steps for Cognitive Attendance System

## ✅ What You Already Have

1. ✅ Project cloned from GitHub
2. ✅ Face encodings built (`models/encodings.json`)
3. ✅ Known faces dataset (`data/known_faces/` with 2 people)
4. ✅ Previous attendance records

## 🎯 What You Need to Do Next

### Step 1: Install Dependencies (REQUIRED)

**You are currently in:** `cogitnitive-attedeance` folder

**Run this command:**
```bash
pip install -r requirements.txt
```

**What will be installed:**
- PyTorch 2.2.2 (~2GB download)
- torchvision, torchaudio
- facenet-pytorch (face recognition)
- OpenCV, NumPy, Pandas, scikit-learn
- Other dependencies

**⏱️ Estimated time:** 10-15 minutes

**⚠️ Important:** This is a large download. Make sure you have:
- Stable internet connection
- At least 5GB free disk space
- Python 3.8+ installed

### Step 2: Verify Installation

After installation completes, test:
```bash
python -c "import torch; import cv2; from facenet_pytorch import MTCNN; print('SUCCESS! All packages installed.')"
```

### Step 3: Run the Attendance System

**Real-time webcam mode:**
```bash
python -m src.main --realtime --camera-index 0 --display --summary data/attendance_summary.csv
```

**What happens:**
- Opens your laptop camera
- Detects faces in real-time
- Recognizes people from your known faces
- Logs attendance automatically
- Shows live video with bounding boxes
- Press `q` to quit

### Step 4: Check Results

After running, check these files:
- `data/attendance_summary.csv` - Summary (present/absent)
- `data/attendance_events.csv` - Detailed event log
- `data/evidence/` - Snapshots of detected faces

## 📋 Quick Command Reference

| Task | Command |
|------|---------|
| **Install dependencies** | `pip install -r requirements.txt` |
| **Run realtime system** | `python -m src.main --realtime --display --summary data/attendance_summary.csv` |
| **Build encodings** (if adding new faces) | `python -m src.build_encodings --dataset-dir data/known_faces --output-path models/encodings.json` |
| **Process images** | `python -m src.main --input-dir data/samples --summary data/attendance_summary.csv` |

## 🔧 Troubleshooting

### If pip install fails:
- Try: `pip install --upgrade pip` first
- Then: `pip install -r requirements.txt`

### If PyTorch installation is slow:
- This is normal - PyTorch is ~2GB
- Be patient, it will complete

### If camera doesn't work:
- Try: `--camera-index 1` instead of `0`
- Close Zoom, Teams, or other camera apps
- Check Windows Privacy Settings → Camera

### If you get "Module not found":
- Make sure you're in `cogitnitive-attedeance` folder
- Verify installation: `pip list | findstr torch`

## 📚 Documentation Files

- `QUICK_START.md` - Quick reference
- `SETUP_GUIDE.md` - Detailed setup instructions
- `README.md` - Full project documentation

## 🚀 Ready to Start?

**Run this now:**
```bash
pip install -r requirements.txt
```

Then follow Step 2 and 3 above!


