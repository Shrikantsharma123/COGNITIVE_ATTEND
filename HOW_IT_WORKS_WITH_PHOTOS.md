# How the System Works When You Upload Photos

## Complete Workflow: From Photos to Attendance Tracking

### Step 1: Upload Photos to `data/known_faces/`

**Directory Structure:**
```
data/known_faces/
    ├── Person1_ID/
    │   ├── photo1.jpg
    │   ├── photo2.jpg
    │   └── photo3.jpg
    ├── Person2_ID/
    │   ├── photo1.jpg
    │   └── photo2.jpg
    └── Person3_ID/
        └── photo1.jpg
```

**Important:**
- Create a **folder for each person** (folder name = Person ID)
- Add **3-5 photos** per person (more = better accuracy)
- Use **clear, front-facing photos**
- Supported formats: `.jpg`, `.jpeg`, `.png`

**Example:**
```
data/known_faces/
    ├── 1MV23AI006/          ← Person ID (folder name)
    │   ├── photo1.jpg
    │   ├── photo2.jpg
    │   └── photo3.jpg
    └── 1MV23AI048/          ← Another Person ID
        ├── photo1.jpg
        └── photo2.jpg
```

### Step 2: Build Face Encodings

After uploading photos, you need to generate face encodings:

```bash
python -m src.build_encodings --dataset-dir data/known_faces --output-path models/encodings.json
```

**What This Does:**
1. **Scans** `data/known_faces/` directory
2. **Finds** all person folders and their images
3. **Detects faces** in each image using MTCNN
4. **Generates embeddings** using FaceNet (InceptionResnetV1)
5. **Saves** encodings to `models/encodings.json`

**Output:**
- Creates `models/encodings.json` with face embeddings
- Each person's photos are processed
- Multiple photos per person = multiple encodings (better matching)

**Example Output:**
```json
[
  {
    "person_id": "1MV23AI006",
    "embedding": [0.123, -0.456, 0.789, ...],
    "metadata": {"source": "photo1.jpg"}
  },
  {
    "person_id": "1MV23AI006",
    "embedding": [0.124, -0.455, 0.788, ...],
    "metadata": {"source": "photo2.jpg"}
  },
  ...
]
```

### Step 3: Run Attendance System

Once encodings are built, run the real-time system:

```bash
python -m src.main --realtime --display --summary data/attendance_summary.csv
```

**What Happens:**

#### A. System Initialization
1. **Loads encodings** from `models/encodings.json`
2. **Creates roster** from all person IDs in encodings
3. **Initializes database** (clears today's records)
4. **Opens camera** (index 0 by default)

#### B. Real-Time Processing Loop

For each camera frame:

1. **Capture Frame**
   ```python
   frame = camera.read()  # Get image from camera
   ```

2. **Detect Faces**
   ```python
   # Uses MTCNN to detect all faces in frame
   faces = detector.detect(frame)
   ```

3. **Generate Embeddings**
   ```python
   # For each detected face, generate embedding
   for face in faces:
       embedding = embedder.encode(face)
   ```

4. **Match Against Known Faces**
   ```python
   # Compare with all known encodings
   for known_face in known_faces:
       distance = cosine_distance(embedding, known_face.embedding)
       if distance < threshold:
           match = known_face.person_id
   ```

5. **Update Database**
   ```python
   # If match found:
   database.mark_present(person_id, timestamp, confidence)
   database.save()  # Real-time update
   ```

6. **Display Results**
   - Shows video feed with bounding boxes
   - Labels recognized faces
   - Updates attendance in real-time

### Step 4: How Recognition Works

**Face Recognition Process:**

1. **Camera captures frame** → RGB image array
2. **MTCNN detects faces** → Face bounding boxes
3. **FaceNet encodes faces** → 512-dimensional embeddings
4. **Compare with known encodings** → Cosine distance
5. **If distance < threshold (0.35)** → Match found!

**Example:**
```
Camera Frame → [Face detected at (100, 50, 200, 150)]
    ↓
FaceNet Encoding → [0.123, -0.456, 0.789, ...] (512 numbers)
    ↓
Compare with known:
    - 1MV23AI006: distance = 0.25 ✅ (match!)
    - 1MV23AI048: distance = 0.65 ❌ (too far)
    ↓
Result: "1MV23AI006" recognized!
    ↓
Database: Mark as PRESENT
```

### Step 5: Database Updates

**When a face is recognized:**

1. **Immediate Update:**
   ```python
   database.mark_present(
       person_id="1MV23AI006",
       timestamp="2025-11-13T10:30:45+00:00",
       confidence=0.75
   )
   ```

2. **Database Saves:**
   - Saves immediately after detection
   - Updates `data/attendance_database.csv`
   - Real-time updates visible

3. **Record Structure:**
   ```csv
   Person ID,Date,Status,Check-In Time,...
   1MV23AI006,2025-11-13,Present,2025-11-13T10:30:45+00:00,...
   ```

### Step 6: End of Session

**When you press 'q' to quit:**

1. **Final Absent Marking:**
   ```python
   # All people in roster who weren't detected → ABSENT
   for person in roster:
       if not detected:
           database.mark_absent(person)
   ```

2. **Final Database Save:**
   - Complete attendance records saved
   - All present/absent status finalized

3. **Statistics:**
   ```
   Present: 2
   Absent: 1
   Total: 3
   ```

## Complete Example Workflow

### 1. Add Photos
```
data/known_faces/
    ├── John_Doe/
    │   ├── john1.jpg
    │   ├── john2.jpg
    │   └── john3.jpg
    └── Jane_Smith/
        ├── jane1.jpg
        └── jane2.jpg
```

### 2. Build Encodings
```bash
python -m src.build_encodings
```
**Output:** `models/encodings.json` created with 5 encodings (3 for John, 2 for Jane)

### 3. Run System
```bash
python -m src.main --realtime --display
```

### 4. What Happens:
- Camera opens
- John appears → Detected → Marked PRESENT → Database updated
- Jane appears → Detected → Marked PRESENT → Database updated
- Unknown person → Not recognized → No update

### 5. View Results
```bash
python view_database.py --today
```

**Output:**
```
Person ID    Status   Check-In Time
John_Doe     Present  2025-11-13T10:30:45
Jane_Smith   Present  2025-11-13T10:31:12
```

## Key Points

### ✅ Multiple Photos = Better Accuracy
- Each photo creates a separate encoding
- System matches against ALL encodings
- Best match is selected
- More photos = more chances to match

### ✅ Real-Time Processing
- Every frame is processed
- Faces detected instantly
- Database updates immediately
- No delay in attendance marking

### ✅ Automatic Roster
- Roster is created from encodings file
- All person IDs from photos are tracked
- No manual roster needed

### ✅ Confidence Scores
- Each match has a confidence score
- Lower distance = higher confidence
- Threshold (0.35) filters uncertain matches

## Troubleshooting

### Photos Not Recognized?
1. **Check photo quality:**
   - Clear, front-facing
   - Good lighting
   - Face clearly visible

2. **Rebuild encodings:**
   ```bash
   python -m src.build_encodings
   ```

3. **Add more photos:**
   - 3-5 photos per person recommended
   - Different angles/lighting

### System Not Finding Faces?
1. **Check if encodings exist:**
   ```bash
   ls models/encodings.json
   ```

2. **Rebuild if needed:**
   ```bash
   python -m src.build_encodings
   ```

3. **Check camera:**
   - Camera working?
   - Good lighting?
   - Face clearly visible?

## Summary

**Workflow:**
1. Upload photos → `data/known_faces/PersonID/`
2. Build encodings → `python -m src.build_encodings`
3. Run system → `python -m src.main --realtime`
4. System recognizes faces → Updates database
5. View results → `python view_database.py`

**The system automatically:**
- Detects faces from camera
- Matches against known encodings
- Marks present/absent
- Updates database in real-time
- Saves evidence images


