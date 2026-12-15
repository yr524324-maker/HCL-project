"""
Generate a DEMO dataset in the Spotify tracks schema.

Why this exists: the full Kaggle 'Spotify Tracks Dataset' CSV is not bundled
with this project. This script creates a clearly-labelled illustrative sample
(same columns, realistic ranges, known data-quality problems injected on
purpose) so the whole pipeline -- cleaning, SQL, dashboard, PPT -- can be run
and verified end to end today.

To use real data: download dataset.csv from Kaggle
(https://www.kaggle.com/datasets/maharshipandya/-spotify-tracks-dataset),
save it as data/spotify_tracks_raw.csv and run clean_and_analyze.py.
Every number in the app/PPT is recomputed from the CSV, nothing is hard-coded.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

# artist, primary genre, base popularity (illustrative)
ARTISTS = [
    ("Taylor Swift", "pop", 92), ("Drake", "hip-hop", 90), ("The Weeknd", "r-n-b", 89),
    ("Bad Bunny", "latin", 89), ("Billie Eilish", "pop", 88), ("Ariana Grande", "pop", 88),
    ("Ed Sheeran", "pop", 87), ("Dua Lipa", "pop", 86), ("Eminem", "hip-hop", 85),
    ("BTS", "k-pop", 86), ("Justin Bieber", "pop", 85), ("Bruno Mars", "pop", 84),
    ("Rihanna", "r-n-b", 84), ("Coldplay", "rock", 83), ("Imagine Dragons", "rock", 82),
    ("Shakira", "latin", 82), ("Kanye West", "hip-hop", 83), ("Post Malone", "hip-hop", 84),
    ("Olivia Rodrigo", "pop", 83), ("Harry Styles", "pop", 84), ("Arijit Singh", "indian", 82),
    ("Pritam", "indian", 78), ("Shreya Ghoshal", "indian", 77), ("Anirudh Ravichander", "indian", 79),
    ("Calvin Harris", "electronic", 80), ("David Guetta", "electronic", 81),
    ("Marshmello", "electronic", 79), ("Avicii", "electronic", 78),
    ("Arctic Monkeys", "indie", 78), ("Lana Del Rey", "indie", 80),
    ("Kendrick Lamar", "hip-hop", 84), ("Travis Scott", "hip-hop", 83),
    ("Karol G", "latin", 82), ("J Balvin", "latin", 80),
    ("Luke Combs", "country", 76), ("Morgan Wallen", "country", 79),
    ("Metallica", "rock", 77), ("Queen", "rock", 80),
    ("SZA", "r-n-b", 82), ("Frank Ocean", "r-n-b", 78),
]

# genre -> danceability, energy, valence, acousticness, speechiness, tempo means
GENRE_PROFILE = {
    "pop":        (0.66, 0.68, 0.55, 0.18, 0.06, 118),
    "hip-hop":    (0.74, 0.66, 0.48, 0.12, 0.18, 112),
    "r-n-b":      (0.68, 0.58, 0.46, 0.24, 0.08, 104),
    "latin":      (0.76, 0.72, 0.66, 0.16, 0.07, 104),
    "k-pop":      (0.70, 0.76, 0.62, 0.14, 0.07, 122),
    "rock":       (0.52, 0.82, 0.50, 0.14, 0.05, 128),
    "indian":     (0.62, 0.60, 0.58, 0.34, 0.05, 108),
    "electronic": (0.72, 0.84, 0.52, 0.08, 0.05, 126),
    "indie":      (0.55, 0.52, 0.42, 0.46, 0.05, 112),
    "country":    (0.58, 0.60, 0.60, 0.38, 0.05, 116),
}

WORDS_A = ["Midnight", "Golden", "Electric", "Silent", "Broken", "Endless", "Velvet",
           "Neon", "Paper", "Wild", "Falling", "Burning", "Crystal", "Lonely", "Summer"]
WORDS_B = ["Heart", "Lights", "Rain", "Echo", "Sky", "Fire", "Dream", "Road",
           "Waves", "Stars", "Shadow", "Love", "City", "Moon", "River"]

rows = []
track_no = 0
for artist, genre, base_pop in ARTISTS:
    n_tracks = int(rng.integers(22, 42))
    d_m, e_m, v_m, a_m, s_m, t_m = GENRE_PROFILE[genre]
    for _ in range(n_tracks):
        track_no += 1
        year = int(rng.choice(range(2015, 2025),
                               p=[.04, .05, .07, .09, .11, .12, .14, .14, .13, .11]))
        dance = float(np.clip(rng.normal(d_m, .11), 0.05, 0.98))
        energy = float(np.clip(rng.normal(e_m, .12), 0.05, 0.99))
        valence = float(np.clip(rng.normal(v_m, .16), 0.02, 0.98))
        acoustic = float(np.clip(rng.normal(a_m, .16), 0.0, 0.98))
        speech = float(np.clip(rng.normal(s_m, .04), 0.02, 0.60))
        tempo = float(np.clip(rng.normal(t_m, 14), 60, 190))
        duration_min = float(np.clip(rng.normal(3.45 - 0.06 * (year - 2015), .55), 1.6, 6.2))
        # Popularity is driven (partly) by audio features -> real correlation to find
        popularity = (base_pop - 14
                      + 16 * (dance - 0.6) + 11 * (energy - 0.65)
                      + 7 * (valence - 0.5) - 9 * (acoustic - 0.25)
                      - 2.2 * (duration_min - 3.2)
                      + 0.55 * (year - 2019)
                      + rng.normal(0, 6.5))
        popularity = int(np.clip(round(popularity), 4, 100))
        streams = int(np.exp(12.3 + 0.075 * popularity + rng.normal(0, .55)))
        month, day = int(rng.integers(1, 13)), int(rng.integers(1, 29))
        rows.append({
            "track_id": f"TRK{track_no:05d}",
            "track_name": f"{rng.choice(WORDS_A)} {rng.choice(WORDS_B)}",
            "artist": artist,
            "genre": genre,
            "release_date": f"{year}-{month:02d}-{day:02d}",
            "release_year": year,
            "streams": streams,
            "popularity": popularity,
            "danceability": round(dance, 3),
            "energy": round(energy, 3),
            "valence": round(valence, 3),
            "acousticness": round(acoustic, 3),
            "speechiness": round(speech, 3),
            "tempo": round(tempo, 1),
            "duration_ms": int(duration_min * 60000),
            "explicit": bool(rng.random() < (0.42 if genre == "hip-hop" else 0.14)),
        })

df = pd.DataFrame(rows)

# --- Inject the data-quality problems named in the project brief -----------
# 1) Duplicate tracks (same track_id appearing again, e.g. single + album)
dupes = df.sample(38, random_state=7)
# 2) Missing release dates
missing_idx = df.sample(52, random_state=11).index
df.loc[missing_idx, "release_date"] = None
df.loc[missing_idx, "release_year"] = None
# 3) Outlier / invalid popularity values (outside Spotify's 0-100 scale)
out_idx = df.sample(14, random_state=13).index
df.loc[out_idx[:8], "popularity"] = [104, 112, 118, 121, 130, 108, 115, 140]
df.loc[out_idx[8:], "popularity"] = [-3, -7, -12, -5, -20, -9]

raw = pd.concat([df, dupes], ignore_index=True).sample(frac=1, random_state=3)
raw.to_csv("data/sample_spotify_tracks_raw.csv", index=False)
print(f"Raw demo dataset written: {len(raw)} rows "
      f"(incl. {len(dupes)} duplicates, {len(missing_idx)} missing release dates, "
      f"{len(out_idx)} invalid popularity values)")
