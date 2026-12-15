"""Build every chart + the star-schema diagram used in the PPT and reports."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

BG, GREEN, WHITE, GREY = "#121212", "#1DB954", "#FFFFFF", "#B3B3B3"
COLORS = ["#1DB954", "#1ED760", "#2DCEC4", "#F59E0B", "#EF4444",
          "#A855F7", "#3B82F6", "#EC4899", "#84CC16", "#F97316"]
plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": BG,
                     "text.color": WHITE, "axes.edgecolor": "#333333",
                     "axes.labelcolor": WHITE, "xtick.color": GREY,
                     "ytick.color": GREY, "font.size": 11})

summary = json.load(open("data/summary.json"))
df = pd.read_csv("data/spotify_tracks_clean.csv")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"charts/{name}", dpi=200, facecolor=BG)
    plt.close(fig)
    print("charts/" + name)


# Top 10 artists -------------------------------------------------------------
top = summary["top10_artists_by_streams"][::-1]
fig, ax = plt.subplots(figsize=(8.6, 6.4))
ax.barh([t["artist"] for t in top],
        [t["total_streams"] / 1e9 for t in top], color=GREEN, height=.62)
for i, t in enumerate(top):
    ax.text(t["total_streams"] / 1e9 + .05, i,
            f"{t['total_streams']/1e9:.2f}B", va="center", color=WHITE)
ax.set_xlabel("Total streams (billions)")
ax.set_title("Top 10 Artists by Total Streams", color=WHITE, fontsize=15, loc="left")
ax.set_xlim(0, max(t["total_streams"] for t in top) / 1e9 * 1.18)
ax.grid(axis="x", color="#2A2A2A"); ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
save(fig, "top10_artists.png")

# Genres ---------------------------------------------------------------------
g = summary["genres"]
fig, ax = plt.subplots(figsize=(8.6, 6.2))
ax.bar([x["genre"] for x in g], [x["total_streams"] / 1e9 for x in g],
       color=COLORS[:len(g)])
ax.set_ylabel("Total streams (billions)")
ax.set_title("Total Streams by Genre", color=WHITE, fontsize=15, loc="left")
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
ax.grid(axis="y", color="#2A2A2A"); ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
save(fig, "genre_streams.png")

# Yearly trends --------------------------------------------------------------
y = pd.DataFrame(summary["yearly_trends"])
fig, ax = plt.subplots(figsize=(8.6, 6.2))
for col, color in [("danceability", GREEN), ("energy", "#F59E0B"),
                   ("valence", "#3B82F6"), ("acousticness", "#EC4899")]:
    ax.plot(y["year"], y[col], marker="o", linewidth=2.4, color=color, label=col)
ax.set_ylim(0, 0.85); ax.set_ylabel("Average feature value (0-1)")
ax.set_title("Yearly Audio-Feature Trends", color=WHITE, fontsize=15, loc="left")
ax.legend(frameon=False, labelcolor=WHITE, ncol=4, loc="upper center",
          bbox_to_anchor=(.5, -0.13))
ax.grid(color="#2A2A2A"); ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
save(fig, "yearly_trends.png")

fig, ax = plt.subplots(figsize=(10, 4.6))
ax.bar(y["year"].astype(str), y["duration_min"], color="#2DCEC4")
ax.plot(y["year"].astype(str), y["avg_popularity"] / 25, color=GREEN,
        marker="o", linewidth=2.4, label="Avg popularity (scaled /25)")
ax.set_ylabel("Average duration (minutes)")
ax.set_title("Tracks Are Getting Shorter as Popularity Rises",
             color=WHITE, fontsize=15, loc="left")
ax.legend(frameon=False, labelcolor=WHITE)
ax.grid(axis="y", color="#2A2A2A"); ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
save(fig, "duration_trend.png")

# Correlation ----------------------------------------------------------------
corr = summary["strongest_correlations"][::-1]
fig, ax = plt.subplots(figsize=(8.6, 6.0))
ax.barh([c["feature"].replace("_ms", "") for c in corr], [c["r"] for c in corr],
        color=[GREEN if c["r"] >= 0 else "#EF4444" for c in corr], height=.6)
for i, c in enumerate(corr):
    ax.text(c["r"] + (0.015 if c["r"] >= 0 else -0.015), i, f"{c['r']:+.2f}",
            va="center", ha="left" if c["r"] >= 0 else "right", color=WHITE)
ax.axvline(0, color=GREY, linewidth=1)
ax.set_xlim(-0.48, 0.48); ax.set_xlabel("Pearson correlation with popularity (r)")
ax.set_title("Which Audio Features Move With Popularity?",
             color=WHITE, fontsize=15, loc="left")
ax.grid(axis="x", color="#2A2A2A"); ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
save(fig, "correlation.png")

# Scatter: danceability vs popularity ---------------------------------------
fig, ax = plt.subplots(figsize=(8.6, 6.2))
for i, genre in enumerate(sorted(df["genre"].unique())):
    sub = df[df["genre"] == genre]
    ax.scatter(sub["danceability"], sub["popularity"], s=16, alpha=.55,
               color=COLORS[i % len(COLORS)], label=genre)
ax.set_xlabel("Danceability (0-1)"); ax.set_ylabel("Popularity (0-100)")
ax.set_title("Danceability vs Popularity, by Genre",
             color=WHITE, fontsize=15, loc="left")
ax.legend(frameon=False, labelcolor=WHITE, ncol=5, loc="upper center",
          bbox_to_anchor=(.5, -0.14), fontsize=9)
ax.grid(color="#2A2A2A"); ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
save(fig, "scatter_dance_popularity.png")

# Data quality ---------------------------------------------------------------
q = summary["quality"]
labels = ["Raw rows", "Duplicates\nremoved", "Missing release\ndates kept*", "Invalid popularity\nfixed", "Clean rows"]
values = [q["rows_raw"], q["duplicate_rows"], q["missing_release_date"],
          q["invalid_popularity"], q["rows_clean"]]
fig, ax = plt.subplots(figsize=(8.6, 5.8))
ax.bar(labels, values, color=[GREY, "#EF4444", "#F59E0B", "#A855F7", GREEN])
for i, v in enumerate(values):
    ax.text(i, v + 25, f"{v:,}", ha="center", color=WHITE, fontweight="bold")
ax.set_ylim(0, q["rows_raw"] * 1.15)
ax.set_title("Data Cleaning: What Was Found and Fixed",
             color=WHITE, fontsize=15, loc="left")
ax.grid(axis="y", color="#2A2A2A"); ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
save(fig, "data_quality.png")

# Star schema diagram --------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 6.2))
ax.set_xlim(0, 11); ax.set_ylim(0, 6.2); ax.axis("off")

def box(x, y, w, h, title, lines, face):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                                facecolor=face, edgecolor=GREEN, linewidth=1.6))
    ax.text(x + w / 2, y + h - .34, title, ha="center", color=WHITE,
            fontsize=12, fontweight="bold")
    ax.text(x + .18, y + h - .78, "\n".join(lines), va="top",
            color="#E5E5E5", fontsize=9.5, linespacing=1.45)

box(3.9, 2.05, 3.2, 2.5, "FACT_STREAMS",
    ["track_key (FK)", "artist_key (FK)", "genre_key (FK)", "date_key (FK)",
     "streams", "popularity", "duration_ms"], "#14532D")
box(0.25, 4.15, 2.9, 1.75, "DIM_TRACK",
    ["track_key (PK)", "track_id, track_name", "explicit, tempo", "audio features"], "#1F2937")
box(0.25, 0.45, 2.9, 1.75, "DIM_ARTIST",
    ["artist_key (PK)", "artist_name", "primary_genre"], "#1F2937")
box(7.85, 4.15, 2.9, 1.75, "DIM_GENRE",
    ["genre_key (PK)", "genre_name"], "#1F2937")
box(7.85, 0.45, 2.9, 1.75, "DIM_DATE",
    ["date_key (PK)", "release_date", "release_year, month"], "#1F2937")
for (x1, y1, x2, y2) in [(3.15, 5.0, 4.4, 4.55), (3.15, 1.3, 4.4, 2.05),
                         (7.85, 5.0, 6.6, 4.55), (7.85, 1.3, 6.6, 2.05)]:
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-",
                                 color=GREEN, linewidth=1.8))
ax.set_title("Star Schema — Music Streaming Trends Analysis",
             color=WHITE, fontsize=16, loc="left", pad=12)
save(fig, "star_schema.png")
print("All charts built.")
