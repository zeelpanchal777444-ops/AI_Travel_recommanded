"""
recommender.py
--------------
AI Recommendation Logic — Project 3 (DecodeLabs Internship)
Approach : Content-Based Filtering
Algorithm : TF-IDF Weighting + Cosine Similarity
Author   : (your name)
"""

import math

# ─────────────────────────────────────────────
#  DATASET  — each destination is an "item"
# ─────────────────────────────────────────────
DESTINATIONS = [
    {
        "name": "Bali",
        "country": "Indonesia",
        "emoji": "🏝️",
        "vibes": ["beach", "nature", "culture", "food", "spiritual"],
        "budget": 2,          # 1=Low … 5=Luxury
        "duration": [1, 2, 3],  # 0=Weekend … 4=Extended
        "why": "Tropical paradise with temples, rice terraces and vibrant food scenes.",
    },
    {
        "name": "Manali",
        "country": "India",
        "emoji": "⛰️",
        "vibes": ["adventure", "nature", "snow", "road_trip", "photography"],
        "budget": 1,
        "duration": [1, 2],
        "why": "Snow-capped Himalayan peaks perfect for trekking and road trips.",
    },
    {
        "name": "Paris",
        "country": "France",
        "emoji": "🗼",
        "vibes": ["culture", "food", "city", "photography", "luxury"],
        "budget": 4,
        "duration": [2, 3],
        "why": "Art, architecture, world-class cuisine and timeless romance.",
    },
    {
        "name": "Santorini",
        "country": "Greece",
        "emoji": "🌊",
        "vibes": ["beach", "luxury", "photography", "city", "food"],
        "budget": 4,
        "duration": [1, 2],
        "why": "Iconic blue domes, cliffside sunsets and crystal-clear Aegean waters.",
    },
    {
        "name": "Kyoto",
        "country": "Japan",
        "emoji": "⛩️",
        "vibes": ["culture", "spiritual", "food", "photography", "nature"],
        "budget": 3,
        "duration": [2, 3],
        "why": "Ancient temples, zen gardens and authentic Japanese street food.",
    },
    {
        "name": "Queenstown",
        "country": "New Zealand",
        "emoji": "🎿",
        "vibes": ["adventure", "nature", "snow", "photography", "road_trip"],
        "budget": 4,
        "duration": [3, 4],
        "why": "Extreme sports capital with jaw-dropping alpine scenery.",
    },
    {
        "name": "Rajasthan",
        "country": "India",
        "emoji": "🏰",
        "vibes": ["culture", "spiritual", "photography", "food", "road_trip"],
        "budget": 1,
        "duration": [3, 4],
        "why": "Magnificent forts, royal heritage and vibrant desert culture.",
    },
    {
        "name": "Maldives",
        "country": "Maldives",
        "emoji": "🐠",
        "vibes": ["beach", "luxury", "nature", "photography"],
        "budget": 5,
        "duration": [1, 2],
        "why": "Overwater bungalows, pristine coral reefs and turquoise lagoons.",
    },
    {
        "name": "Machu Picchu",
        "country": "Peru",
        "emoji": "🦙",
        "vibes": ["adventure", "culture", "nature", "photography", "backpacking"],
        "budget": 2,
        "duration": [3, 4],
        "why": "Ancient Incan citadel perched in the clouds of the Andes.",
    },
    {
        "name": "Istanbul",
        "country": "Turkey",
        "emoji": "🕌",
        "vibes": ["culture", "food", "spiritual", "city", "photography"],
        "budget": 2,
        "duration": [2, 3],
        "why": "Where East meets West — bazaars, mosques and incredible cuisine.",
    },
    {
        "name": "Thailand",
        "country": "Thailand",
        "emoji": "🐘",
        "vibes": ["beach", "food", "adventure", "culture", "backpacking"],
        "budget": 1,
        "duration": [3, 4],
        "why": "Budget-friendly paradise with beaches, temples and street food.",
    },
    {
        "name": "Iceland",
        "country": "Iceland",
        "emoji": "🌋",
        "vibes": ["nature", "adventure", "photography", "snow", "road_trip"],
        "budget": 5,
        "duration": [2, 3],
        "why": "Northern lights, volcanoes, geysers and dramatic landscapes.",
    },
    {
        "name": "Goa",
        "country": "India",
        "emoji": "🌴",
        "vibes": ["beach", "food", "city", "backpacking"],
        "budget": 1,
        "duration": [1, 2],
        "why": "Laid-back beach vibes, fresh seafood and vibrant nightlife.",
    },
    {
        "name": "Safari Kenya",
        "country": "Kenya",
        "emoji": "🦁",
        "vibes": ["nature", "adventure", "photography"],
        "budget": 4,
        "duration": [3, 4],
        "why": "Witness the Great Migration and Africa's Big Five up close.",
    },
    {
        "name": "New York",
        "country": "USA",
        "emoji": "🗽",
        "vibes": ["city", "culture", "food", "luxury", "photography"],
        "budget": 5,
        "duration": [2, 3],
        "why": "The city that never sleeps — world-class arts, food and energy.",
    },
]

# All unique vibe categories — this is our "vocabulary"
ALL_VIBES = [
    "adventure", "nature", "culture", "beach", "food",
    "luxury", "backpacking", "spiritual", "photography",
    "city", "snow", "road_trip",
]

# Frontend label → internal category mapping
LABEL_TO_CAT = {
    "Adventure":        "adventure",
    "Beach & Sun":      "beach",
    "Nature & Wildlife":"nature",
    "Culture & History":"culture",
    "Food & Cuisine":   "food",
    "City Life":        "city",
    "Spiritual":        "spiritual",
    "Photography":      "photography",
    "Luxury":           "luxury",
    "Backpacking":      "backpacking",
    "Road Trip":        "road_trip",
    "Winter & Snow":    "snow",
}


# ─────────────────────────────────────────────
#  STEP 1 — TF-IDF  (feature weighting)
# ─────────────────────────────────────────────

def compute_idf(destinations, vocab):
    """
    IDF = log( Total Documents / Documents containing term )
    Rare vibes get a higher weight; common ones are penalised.
    """
    N = len(destinations)
    idf = {}
    for term in vocab:
        df = sum(1 for d in destinations if term in d["vibes"])
        # +1 smoothing to avoid log(0)
        idf[term] = math.log((N + 1) / (df + 1)) + 1
    return idf


def build_tfidf_vector(vibes_list, idf, vocab):
    """
    TF  = count of term in doc / total terms in doc
    TF-IDF = TF * IDF
    Returns a dictionary {term: weight}
    """
    total = len(vibes_list)
    vector = {}
    for term in vocab:
        tf = vibes_list.count(term) / total if total > 0 else 0
        vector[term] = tf * idf[term]
    return vector


# ─────────────────────────────────────────────
#  STEP 2 — Cosine Similarity
# ─────────────────────────────────────────────

def cosine_similarity(vec_a, vec_b, vocab):
    """
    cos(θ) = (A · B) / (||A|| × ||B||)
    Returns a score between 0 (no match) and 1 (perfect match).
    """
    dot_product  = sum(vec_a[t] * vec_b[t] for t in vocab)
    magnitude_a  = math.sqrt(sum(vec_a[t] ** 2 for t in vocab))
    magnitude_b  = math.sqrt(sum(vec_b[t] ** 2 for t in vocab))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


# ─────────────────────────────────────────────
#  STEP 3 — Budget & Duration bonus scoring
# ─────────────────────────────────────────────

def budget_score(user_budget, dest_budget):
    """Closer the budget, higher the score (0–1)."""
    diff = abs(user_budget - dest_budget)
    return 1.0 - (diff / 4.0)


def duration_score(user_duration, dest_durations):
    """1.0 if duration matches, 0.5 otherwise."""
    return 1.0 if user_duration in dest_durations else 0.5


# ─────────────────────────────────────────────
#  MAIN PIPELINE  — Ingest → Score → Sort → Filter
# ─────────────────────────────────────────────

def get_recommendations(user_labels, user_budget, user_duration, top_n=5):
    """
    Pipeline:
      1. Ingestion  — convert user labels → internal vibe categories
      2. TF-IDF     — build weighted vectors for user + every destination
      3. Scoring    — cosine similarity + budget/duration bonus
      4. Sorting    — descending by final score
      5. Filtering  — return only Top-N results
    """

    # --- 1. INGESTION ---
    user_vibes = [LABEL_TO_CAT[lbl] for lbl in user_labels if lbl in LABEL_TO_CAT]

    # --- 2. TF-IDF vectors ---
    idf        = compute_idf(DESTINATIONS, ALL_VIBES)
    user_vec   = build_tfidf_vector(user_vibes, idf, ALL_VIBES)

    scored = []
    for dest in DESTINATIONS:
        dest_vec   = build_tfidf_vector(dest["vibes"], idf, ALL_VIBES)

        # --- 3. SCORING ---
        vibe_sim   = cosine_similarity(user_vec, dest_vec, ALL_VIBES)
        bscore     = budget_score(user_budget, dest["budget"])
        dscore     = duration_score(user_duration, dest["duration"])

        # Weighted final score
        final = (vibe_sim * 0.60) + (bscore * 0.25) + (dscore * 0.15)

        scored.append({
            "name":       dest["name"],
            "country":    dest["country"],
            "emoji":      dest["emoji"],
            "tags":       dest["vibes"],
            "why":        dest["why"],
            "score":      round(final * 100, 1),   # as percentage
            "vibe_score": round(vibe_sim * 100, 1),
            "budget_match": round(bscore * 100, 1),
        })

    # --- 4. SORTING ---
    scored.sort(key=lambda x: x["score"], reverse=True)

    # --- 5. FILTERING (Top-N) ---
    return scored[:top_n]


# ─────────────────────────────────────────────
#  Quick CLI test (run: python recommender.py)
# ─────────────────────────────────────────────
if __name__ == "__main__":
    test_vibes    = ["Adventure", "Nature & Wildlife", "Photography"]
    test_budget   = 2
    test_duration = 3

    print("\n=== Travel Destination Recommender ===")
    print(f"User vibes   : {test_vibes}")
    print(f"Budget level : {test_budget}/5")
    print(f"Duration idx : {test_duration}")
    print("\nTop Recommendations:")
    print("-" * 45)

    results = get_recommendations(test_vibes, test_budget, test_duration)
    for i, r in enumerate(results, 1):
        print(f"{i}. {r['emoji']}  {r['name']}, {r['country']}")
        print(f"   Match Score  : {r['score']}%")
        print(f"   Vibe Match   : {r['vibe_score']}%")
        print(f"   Budget Match : {r['budget_match']}%")
        print(f"   Why          : {r['why']}")
        print()
