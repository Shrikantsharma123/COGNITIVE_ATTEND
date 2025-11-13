# Camera Improvements for Multi-Face Detection

## Enhancements Made

### 1. ✅ High-Resolution Camera Settings
- **Resolution**: Set to 1280x720 (HD) for better face detection
- **Frame Rate**: 30 FPS for smooth video
- **Auto-exposure**: Enabled for optimal lighting
- **Auto-focus**: Enabled if camera supports it
- **Brightness/Contrast/Saturation**: Balanced settings

### 2. ✅ Frame Enhancement
- **CLAHE (Contrast Limited Adaptive Histogram Equalization)**: Improves contrast
- **Sharpening**: Enhances edges for better face detection
- **Color Space Optimization**: Uses LAB color space for better enhancement

### 3. ✅ Multi-Face Detection
- **MTCNN with `keep_all=True`**: Detects ALL faces in frame simultaneously
- **Batch Processing**: All faces processed together for efficiency
- **Real-time Updates**: Database updates for all detected faces immediately

### 4. ✅ Visual Feedback
- **Bounding Boxes**: Green boxes for recognized faces, red for unknown
- **Labels**: Shows person ID and confidence for each face
- **Status Display**: Shows all recognized names and face count
- **Real-time Counter**: Displays total faces detected

### 5. ✅ Database Updates
- **Simultaneous Updates**: All recognized faces update database at once
- **Real-time Saving**: Database saves immediately after each detection
- **Multiple Person Support**: Handles multiple people in same frame

## How It Works

### Camera Configuration
```python
# Sets high resolution
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# Optimizes settings
cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.75)
cap.set(cv2.CAP_PROP_BRIGHTNESS, 0.5)
cap.set(cv2.CAP_PROP_CONTRAST, 0.5)
```

### Frame Enhancement
```python
# CLAHE for contrast improvement
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

# Sharpening for better edges
kernel = np.array([[-1, -1, -1],
                  [-1,  9, -1],
                  [-1, -1, -1]])
```

### Multi-Face Processing
```python
# Detects ALL faces in frame
matches, face_locations = pipeline.run_on_array(frame, return_locations=True)

# Updates database for all recognized faces
for event in events:
    database.mark_present(person_id, timestamp, confidence)
```

## Visual Display

### What You'll See:
- **Green boxes**: Recognized faces with person ID and confidence
- **Red boxes**: Unknown faces
- **Top bar**: List of all recognized names
- **Bottom counter**: Total faces detected
- **Real-time updates**: All information updates as faces are detected

### Example Display:
```
┌─────────────────────────────────────────┐
│ Recognized: John, Jane | Unknown: 1    │ ← Status bar
│                                         │
│  ┌─────┐      ┌─────┐                  │
│  │John │      │Jane │                  │ ← Bounding boxes
│  │0.25 │      │0.32 │                  │
│  └─────┘      └─────┘                  │
│                                         │
│  ┌─────┐                               │
│  │???? │                               │ ← Unknown face
│  │0.65 │                               │
│  └─────┘                               │
│                                         │
│ Total Faces Detected: 3                │ ← Counter
└─────────────────────────────────────────┘
```

## Performance

### Optimizations:
- **Frame skipping**: Processes every N-th frame (configurable)
- **Batch processing**: All faces processed together
- **Efficient encoding**: Uses GPU if available
- **Smart filtering**: Only processes high-confidence detections (>90%)

### Database Updates:
- **Immediate**: Saves after each detection
- **Efficient**: Batch updates for multiple faces
- **Real-time**: Always up-to-date

## Usage

### Run with Enhanced Camera:
```bash
python -m src.main --realtime --display --summary data/attendance_summary.csv
```

### What Happens:
1. Camera opens with HD resolution (1280x720)
2. Frames are enhanced for clarity
3. ALL faces detected simultaneously
4. Each face recognized and matched
5. Database updated for all recognized faces
6. Visual display shows all faces with boxes

## Benefits

✅ **Better Clarity**: Enhanced frames improve detection accuracy
✅ **Multi-Face**: Detects and processes multiple faces at once
✅ **Real-time**: Updates happen immediately
✅ **Visual Feedback**: See all detected faces with labels
✅ **Efficient**: Batch processing for performance
✅ **Accurate**: High-resolution and enhancement improve recognition

## Technical Details

### Camera Settings:
- Resolution: 1280x720 (can be adjusted based on camera)
- FPS: 30 (smooth video)
- Auto-exposure: Enabled
- Auto-focus: Enabled (if supported)

### Enhancement Pipeline:
1. Convert to LAB color space
2. Apply CLAHE to L channel
3. Merge channels
4. Apply sharpening filter
5. Blend for optimal result

### Detection Pipeline:
1. MTCNN detects all faces
2. Filters by confidence (>90%)
3. Batch encodes all faces
4. Matches against known encodings
5. Returns all matches with locations

## Notes

- Camera resolution may vary based on hardware capabilities
- Enhancement adds minimal processing overhead
- Multi-face detection is automatic (no configuration needed)
- Database updates are atomic (all faces updated together)


