# Troubleshooting Guide

## Common Issues and Solutions

### 1. NumPy DLL Import Error

**Error:**
```
ImportError: DLL load failed while importing _multiarray_umath
ImportError: numpy._core.multiarray failed to import
```

**Solution:**
```bash
pip uninstall numpy -y
pip install "numpy>=1.26.0,<2.0.0" --force-reinstall --no-cache-dir
```

**Why:** NumPy 2.x is incompatible with facenet-pytorch. Use NumPy 1.26.x.

---

### 2. Camera Not Working

**Error:**
```
RuntimeError: Unable to open camera index 0
```

**Solutions:**
1. Try different camera index:
   ```bash
   python -m src.main --realtime --camera-index 1
   ```

2. Close other apps using camera (Zoom, Teams, etc.)

3. Check Windows Privacy Settings → Camera → Enable for desktop apps

---

### 3. No Faces Detected in Photos

**Problem:** Encodings not generated from photos

**Solutions:**
1. Check photo quality:
   - Clear, front-facing
   - Good lighting
   - Face clearly visible

2. Rebuild encodings:
   ```bash
   python -m src.build_encodings --dataset-dir data/known_faces
   ```

3. Check if faces are detected:
   - Look for warnings in build_encodings output
   - Try different photos

---

### 4. Poor Recognition Accuracy

**Problem:** Faces not recognized correctly

**Solutions:**
1. Add more photos per person (3-5 recommended)
2. Use better quality photos
3. Ensure photos are similar to camera conditions
4. Rebuild encodings after adding photos

---

### 5. Module Not Found Errors

**Error:**
```
ModuleNotFoundError: No module named 'cv2'
```

**Solution:**
```bash
pip install -r requirements.txt
```

If specific package fails:
```bash
pip install opencv-python pandas numpy torch facenet-pytorch
```

---

### 6. PyTorch Installation Issues

**Error:** PyTorch installation fails or is slow

**Solutions:**
1. Install PyTorch separately:
   ```bash
   pip install torch torchvision torchaudio
   ```

2. For CPU-only (if GPU fails):
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
   ```

---

### 7. Database Not Updating

**Problem:** Database shows old data

**Solution:**
- Database clears today's records when camera starts
- This is normal behavior
- Historical data (previous days) is preserved

---

### 8. Permission Errors

**Error:**
```
PermissionError: [WinError 5] Access is denied
```

**Solutions:**
1. Run PowerShell as Administrator
2. Or use user installation:
   ```bash
   pip install --user package_name
   ```

---

### 9. Out of Memory Errors

**Error:**
```
RuntimeError: CUDA out of memory
```

**Solutions:**
1. Reduce batch size in processing
2. Use CPU instead of GPU:
   - System will auto-detect and use CPU if GPU unavailable
3. Close other applications using GPU

---

### 10. Encodings File Not Found

**Error:**
```
FileNotFoundError: models/encodings.json not found
```

**Solution:**
```bash
python -m src.build_encodings --dataset-dir data/known_faces --output-path models/encodings.json
```

---

## Quick Diagnostic Commands

```bash
# Check Python version
python --version

# Check installed packages
pip list | findstr "numpy opencv pandas torch"

# Test imports
python -c "import numpy; import cv2; import pandas; import torch; print('All OK!')"

# Test encodings
python -m src.build_encodings --log-level INFO

# Test camera
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK!' if cap.isOpened() else 'Camera failed'); cap.release()"
```

## Getting Help

If issues persist:
1. Check error messages carefully
2. Verify all dependencies are installed correctly
3. Ensure Python version is 3.8-3.12
4. Check that photos are in correct format and location
5. Verify camera permissions and availability


