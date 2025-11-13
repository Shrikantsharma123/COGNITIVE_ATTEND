# Cognitive Attendance System - Setup Guide

## Step 1: Navigate to Project Directory

```bash
cd cogitnitive-attedeance
```

## Step 2: Create Virtual Environment (Recommended)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If you get an execution policy error, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**Important:** This will install:
- PyTorch (large download, ~2GB)
- facenet-pytorch (face recognition)
- OpenCV, NumPy, Pandas, etc.

**Note:** Installation may take 10-15 minutes depending on your internet speed.

## Step 4: Verify Installation

Test if packages are installed:
```bash
python -c "import torch; import cv2; from facenet_pytorch import MTCNN; print('SUCCESS!')"
```

## Step 5: Build Face Encodings

Before running the system, you need to generate face encodings from your known faces:

```bash
python -m src.build_encodings --dataset-dir data/known_faces --output-path models/encodings.json
```

This will:
- Read all images from `data/known_faces/` (you already have some: 1MV23AI006, 1MV23AI048)
- Generate face embeddings
- Save to `models/encodings.json`

## Step 6: Run the System

### Option A: Real-time Webcam Mode (Recommended)

```bash
python -m src.main --realtime --camera-index 0 --display --summary data/attendance_summary.csv
```

**Options:**
- `--realtime`: Enable webcam mode
- `--camera-index 0`: Use camera 0 (change if needed)
- `--display`: Show live video feed
- `--summary`: Output file for attendance summary
- Press `q` to quit

### Option B: Process Images from Directory

```bash
python -m src.main --input-dir data/samples --summary data/attendance_summary.csv --event-log data/attendance_events.csv
```

## Step 7: Check Results

After running, check:
- `data/attendance_summary.csv` - Summary of present/absent
- `data/attendance_events.csv` - Detailed event log
- `data/evidence/` - Snapshots of detected faces

## Quick Reference Commands

| Task | Command |
|------|---------|
| Build encodings | `python -m src.build_encodings --dataset-dir data/known_faces --output-path models/encodings.json` |
| Run realtime | `python -m src.main --realtime --display --summary data/attendance_summary.csv` |
| Process images | `python -m src.main --input-dir data/samples --summary data/attendance_summary.csv` |
| With YOLO | `python -m src.main --realtime --enable-yolo --display` |

## Troubleshooting

### PyTorch Installation Issues
- If PyTorch fails, install separately: `pip install torch torchvision torchaudio`
- For CPU-only: `pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu`

### Camera Not Working
- Try different camera index: `--camera-index 1`
- Close other apps using camera
- Check Windows Privacy Settings → Camera

### No Faces Detected
- Ensure images in `data/known_faces/` have clear faces
- Check if encodings were generated: `models/encodings.json` should exist
- Rebuild encodings if needed

### Module Not Found Errors
- Make sure virtual environment is activated
- Reinstall: `pip install -r requirements.txt`

## Current Status

✅ You already have:
- Face images in `data/known_faces/1MV23AI006/` and `data/known_faces/1MV23AI048/`
- Some evidence images in `data/evidence/`
- Attendance summary in `data/attendance_summary.csv`

⚠️ You need to:
1. Install dependencies (Step 3)
2. Build encodings (Step 5) - if not already done
3. Run the system (Step 6)


