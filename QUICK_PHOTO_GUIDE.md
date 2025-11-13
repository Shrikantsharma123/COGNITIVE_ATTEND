# Quick Guide: Adding Photos and Running the System

## Step-by-Step Process

### 1️⃣ Add Photos to `data/known_faces/`

**Create folder structure:**
```
data/known_faces/
    ├── Person1_ID/          ← Folder name = Person ID
    │   ├── photo1.jpg
    │   ├── photo2.jpg
    │   └── photo3.jpg
    └── Person2_ID/
        ├── photo1.jpg
        └── photo2.jpg
```

**Tips:**
- ✅ Use clear, front-facing photos
- ✅ 3-5 photos per person (more = better)
- ✅ Good lighting
- ✅ Face clearly visible
- ❌ Avoid sunglasses, masks, side profiles

### 2️⃣ Build Face Encodings

**Run this command:**
```bash
python -m src.build_encodings --dataset-dir data/known_faces --output-path models/encodings.json
```

**What it does:**
- Scans all folders in `data/known_faces/`
- Detects faces in each photo
- Generates face embeddings
- Saves to `models/encodings.json`

**Output:**
```
INFO: Encoded 1MV23AI006 from photo1.jpg
INFO: Encoded 1MV23AI006 from photo2.jpg
INFO: Encoded 1MV23AI048 from photo1.jpg
INFO: Saved 3 encodings to models/encodings.json
```

### 3️⃣ Run Attendance System

**Start the system:**
```bash
python -m src.main --realtime --display --summary data/attendance_summary.csv
```

**What happens:**
1. Loads encodings from `models/encodings.json`
2. Opens camera
3. Detects faces in real-time
4. Matches against known faces
5. Updates database automatically

### 4️⃣ View Results

**While running or after:**
```bash
python view_database.py --today
```

## How Recognition Works

```
Camera Frame
    ↓
[Face Detected] → MTCNN detector finds faces
    ↓
[Face Encoded] → FaceNet generates 512-dim embedding
    ↓
[Compare] → Cosine distance with all known encodings
    ↓
[Match Found?] → If distance < 0.35 → RECOGNIZED!
    ↓
[Update Database] → Mark as PRESENT → Save immediately
```

## Example

**You have:**
```
data/known_faces/
    ├── John/
    │   ├── john1.jpg
    │   └── john2.jpg
    └── Jane/
        └── jane1.jpg
```

**After building encodings:**
- `models/encodings.json` contains 3 encodings

**When camera runs:**
- John appears → Matches john1.jpg or john2.jpg → PRESENT
- Jane appears → Matches jane1.jpg → PRESENT
- Unknown person → No match → Not recorded

## Adding New Photos

**To add a new person:**
1. Create folder: `data/known_faces/NewPerson/`
2. Add photos: `NewPerson/photo1.jpg`, `photo2.jpg`
3. Rebuild encodings: `python -m src.build_encodings`
4. Run system: `python -m src.main --realtime`

**To add photos to existing person:**
1. Add photos to existing folder: `data/known_faces/John/photo3.jpg`
2. Rebuild encodings: `python -m src.build_encodings`
3. System will use new photos automatically

## Important Notes

- **Rebuild encodings** after adding/modifying photos
- **Multiple photos** improve recognition accuracy
- **Database updates** in real-time as faces are detected
- **Today's records** are cleared when camera starts
- **Historical data** (previous days) is preserved

## Troubleshooting

**Photos not recognized?**
- Rebuild encodings: `python -m src.build_encodings`
- Check photo quality (clear, front-facing)
- Add more photos (3-5 recommended)

**System not finding faces?**
- Check if `models/encodings.json` exists
- Rebuild encodings if needed
- Check camera lighting and positioning


