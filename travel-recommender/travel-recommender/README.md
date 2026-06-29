# 🌍 Travel Destination Recommender
### DecodeLabs Internship — Artificial Intelligence · Project 3

---

## What this project does

A content-based AI recommendation system that matches a user's travel
preferences to the best-fit destinations using:

- **TF-IDF Weighting** — gives higher importance to specific/rare travel vibes
- **Cosine Similarity** — measures the angular closeness between user vector and destination vectors
- **Weighted Scoring** — combines vibe match (60%), budget fit (25%) and duration fit (15%)
- **Top-N Filtering** — returns only the 5 most relevant results

---

## File Structure

```
travel-recommender/
│
├── app.py               ← Flask web server (routes)
├── recommender.py       ← Core AI logic (TF-IDF + Cosine Similarity)
├── requirements.txt     ← Python dependencies
│
├── templates/
│   └── index.html       ← Main UI page
│
└── static/
    ├── css/
    │   └── style.css    ← All styling
    └── js/
        └── app.js       ← Frontend interactions + API calls
```

---

## How to Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Flask server
```bash
python app.py
```

### 3. Open in browser
```
http://127.0.0.1:5000
```

---

## Test the AI logic directly (no browser needed)

```bash
python recommender.py
```

---

## Algorithm Explanation (for mentor/viva)

### Step 1 — Ingestion
User selects travel vibes (e.g. Adventure, Photography, Nature).
These are mapped to internal category labels and stored as a list.

### Step 2 — TF-IDF Vectorization
Every destination and the user profile is converted to a numerical vector.

```
TF  = count of vibe in item / total vibes in item
IDF = log( Total destinations / Destinations having that vibe ) + 1
TF-IDF weight = TF × IDF
```

Rare vibes (like "Spiritual") get a higher IDF weight than common ones (like "Beach").

### Step 3 — Cosine Similarity
```
cos(θ) = (User Vector · Destination Vector) / (|User Vector| × |Destination Vector|)
```
Score of 1.0 = perfect match, 0.0 = no similarity.

### Step 4 — Final Weighted Score
```
Final Score = (Cosine Similarity × 0.60)
            + (Budget Match     × 0.25)
            + (Duration Match   × 0.15)
```

### Step 5 — Sort & Filter
Results sorted in descending order. Top 5 shown to user.

---

Built by: (Your Name)
Batch: 2026 | DecodeLabs
