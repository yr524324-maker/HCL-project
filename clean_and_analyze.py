"""
Music Streaming Trends Analysis -- cleaning + analysis pipeline.

Input : data/sample_spotify_tracks_raw.csv  (or your real Kaggle CSV with the
        same columns -- pass its path as the first argument)
Output: data/spotify_tracks_clean.csv
        data/summary.json   (every KPI used by the app, PPT and reports)

Cleaning rules (each one is counted in the data-quality report):
  1. Duplicate tracks      -> keep first row per track_id
  2. Missing release dates -> row kept for artist/genre KPIs, excluded from
                              yearly trends (flagged has_release_date = 0)
  3. Invalid popularity    -> values outside 0-100 are set to NaN, then filled
                              with the genre median (never silently dropped)
  4. Popularity outliers   -> IQR outliers are flagged, not deleted
  5. Types/ranges          -> numeric coercion, feature ranges clipped to [0,1]
"""
import json
import sys

import numpy as np
import pandas as pd

SRC = sys.argv[1] if len(sys.argv) > 1 else "data/sample_spotify_tracks_raw.csv"
FEATURES = ["danceability", "energy", "valence", "acousticness",
            "speechiness", "tempo", "duration_ms"]

raw = pd.read_csv(SRC)
quality = {"rows_raw": int(len(raw))}

df = raw.copy()
# 1) Duplicates -------------------------------------------------------------
quality["duplicate_rows"] = int(df.duplicated(subset=["track_id"]).sum())
df = df.drop_duplicates(subset=["track_id"], keep="first")

# 2) Missing release dates --------------------------------------------------
df["release_date"] = pd.to_datetime(df["release_date"], errors="coerce")
quality["missing_release_date"] = int(df["release_date"].isna().sum())
df["has_release_date"] = df["release_date"].notna().astype(int)
df["release_year"] = df["release_date"].dt.year

# 3) Invalid popularity -----------------------------------------------------
df["popularity"] = pd.to_numeric(df["popularity"], errors="coerce")
invalid = df["popularity"].notna() & ~df["popularity"].between(0, 100)
quality["invalid_popularity"] = int(invalid.sum())
df.loc[invalid, "popularity"] = np.nan
quality["missing_popularity_after_validation"] = int(df["popularity"].isna().sum())
df["popularity"] = df.groupby("genre")["popularity"].transform(
    lambda s: s.fillna(s.median()))

# 4) Popularity outliers (IQR) -- flagged, kept -----------------------------
q1, q3 = df["popularity"].quantile([0.25, 0.75])
iqr = q3 - q1
df["popularity_outlier"] = (~df["popularity"].between(q1 - 1.5 * iqr,
                                                      q3 + 1.5 * iqr)).astype(int)
quality["popularity_iqr_outliers"] = int(df["popularity_outlier"].sum())

# 5) Types and feature ranges ----------------------------------------------
for col in FEATURES + ["streams"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
for col in ["danceability", "energy", "valence", "acousticness", "speechiness"]:
    df[col] = df[col].clip(0, 1)
df["genre"] = df["genre"].str.strip().str.lower()
df["artist"] = df["artist"].str.strip()
quality["rows_clean"] = int(len(df))
quality["rows_removed"] = quality["rows_raw"] - quality["rows_clean"]

df.to_csv("data/spotify_tracks_clean.csv", index=False)

# ---------------------------------------------------------------- analysis --
def top_artists(frame, n=10):
    g = (frame.groupby("artist")
              .agg(total_streams=("streams", "sum"),
                   tracks=("track_id", "count"),
                   avg_popularity=("popularity", "mean"))
              .sort_values("total_streams", ascending=False).head(n))
    return [{"artist": a, "total_streams": int(r.total_streams),
             "tracks": int(r.tracks),
             "avg_popularity": round(float(r.avg_popularity), 1)}
            for a, r in g.iterrows()]

# Verification: recompute the ranking a second, independent way (plain loops)
check = {}
for _, r in df.iterrows():
    check[r["artist"]] = check.get(r["artist"], 0) + int(r["streams"])
check_top10 = [a for a, _ in sorted(check.items(), key=lambda kv: -kv[1])[:10]]
top10 = top_artists(df)
assert [t["artist"] for t in top10] == check_top10, "Top-10 verification failed!"

genres = (df.groupby("genre")
            .agg(tracks=("track_id", "count"), total_streams=("streams", "sum"),
                 avg_popularity=("popularity", "mean"),
                 avg_danceability=("danceability", "mean"),
                 avg_energy=("energy", "mean"))
            .sort_values("total_streams", ascending=False))
genre_rows = [{"genre": g, "tracks": int(r.tracks),
               "total_streams": int(r.total_streams),
               "avg_popularity": round(float(r.avg_popularity), 1),
               "avg_danceability": round(float(r.avg_danceability), 3),
               "avg_energy": round(float(r.avg_energy), 3)}
              for g, r in genres.iterrows()]

dated = df[df["has_release_date"] == 1]
yearly = (dated.groupby("release_year")
               .agg(tracks=("track_id", "count"),
                    avg_popularity=("popularity", "mean"),
                    danceability=("danceability", "mean"),
                    energy=("energy", "mean"),
                    valence=("valence", "mean"),
                    acousticness=("acousticness", "mean"),
                    duration_min=("duration_ms", lambda s: s.mean() / 60000))
               .round(3))
yearly_rows = [{"year": int(y), **{k: (int(v) if k == "tracks" else float(v))
                                   for k, v in r.items()}}
               for y, r in yearly.iterrows()]

corr = {f: round(float(df[f].corr(df["popularity"])), 3) for f in FEATURES}
corr_ranked = sorted(corr.items(), key=lambda kv: -abs(kv[1]))

summary = {
    "source_file": SRC,
    "quality": quality,
    "kpis": {
        "total_tracks": int(len(df)),
        "total_artists": int(df["artist"].nunique()),
        "total_genres": int(df["genre"].nunique()),
        "total_streams": int(df["streams"].sum()),
        "avg_popularity": round(float(df["popularity"].mean()), 1),
        "avg_duration_min": round(float(df["duration_ms"].mean() / 60000), 2),
        "year_min": int(dated["release_year"].min()),
        "year_max": int(dated["release_year"].max()),
        "explicit_pct": round(float(df["explicit"].astype(str)
                                     .isin(["True", "true", "1"]).mean() * 100), 1),
    },
    "top10_artists_by_streams": top10,
    "top10_verified": True,
    "genres": genre_rows,
    "yearly_trends": yearly_rows,
    "correlation_with_popularity": corr,
    "strongest_correlations": [{"feature": f, "r": r} for f, r in corr_ranked],
}
with open("data/summary.json", "w") as fh:
    json.dump(summary, fh, indent=2)

print(f"Clean rows: {quality['rows_clean']} of {quality['rows_raw']} raw "
      f"({quality['duplicate_rows']} duplicates removed, "
      f"{quality['missing_release_date']} missing release dates, "
      f"{quality['invalid_popularity']} invalid popularity values fixed)")
print("Top 10 artists by streams (verified two ways):")
for i, t in enumerate(top10, 1):
    print(f"  {i:2d}. {t['artist']:<24} {t['total_streams']:>15,} streams")
print("Correlation with popularity:",
      ", ".join(f"{f} r={r:+.2f}" for f, r in corr_ranked))
