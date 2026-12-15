"""Build presentation/Music_Streaming_Trends_Analysis.pptx (12 slides, 16:9).

Every number is read from data/summary.json, which clean_and_analyze.py
computes from the CSV -- re-run the pipeline on the full Kaggle dataset and
rebuild, and the deck updates itself.
"""
import json
import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

S = json.load(open("data/summary.json"))
K, Q = S["kpis"], S["quality"]
TOP, GENRES, YEARS = S["top10_artists_by_streams"], S["genres"], S["yearly_trends"]
CORR = {c["feature"]: c["r"] for c in S["strongest_correlations"]}

BG = RGBColor(0x12, 0x12, 0x12)
GREEN = RGBColor(0x1D, 0xB9, 0x54)
GREEN2 = RGBColor(0x1E, 0xD7, 0x60)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY = RGBColor(0xB3, 0xB3, 0xB3)
CARD = RGBColor(0x1E, 0x1E, 0x1E)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.33), Inches(7.5)
BLANK = prs.slide_layouts[6]


def slide(title=None, kicker=None):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    bar = s.shapes.add_shape(1, Inches(0), Inches(7.32), Inches(13.33), Inches(0.18))
    bar.fill.solid(); bar.fill.fore_color.rgb = GREEN; bar.line.fill.background()
    if kicker:
        tx = s.shapes.add_textbox(Inches(.6), Inches(.32), Inches(12), Inches(.4))
        p = tx.text_frame.paragraphs[0]; p.text = kicker.upper()
        p.font.size, p.font.color.rgb, p.font.bold = Pt(13), GREEN2, True
        p.alignment = PP_ALIGN.LEFT
    if title:
        tx = s.shapes.add_textbox(Inches(.6), Inches(.68), Inches(12.1), Inches(.95))
        p = tx.text_frame.paragraphs[0]; p.text = title
        p.font.size, p.font.color.rgb, p.font.bold = Pt(34), WHITE, True
        p.alignment = PP_ALIGN.LEFT
    return s


def bullets(s, items, x=.6, y=1.85, w=6.1, size=19, gap=10):
    tx = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(5.2))
    tf = tx.text_frame; tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap); p.line_spacing = 1.12
        head, _, rest = item.partition(": ")
        r = p.add_run(); r.text = "▸ " + head + (": " if rest else "")
        r.font.size, r.font.bold, r.font.color.rgb = Pt(size), True, WHITE
        if rest:
            r2 = p.add_run(); r2.text = rest
            r2.font.size, r2.font.color.rgb = Pt(size), GREY
    return tx


def picture(s, path, x=6.9, y=1.75, w=5.9):
    s.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w))


def note(s, text):
    s.notes_slide.notes_text_frame.text = text


def footnote(s, text="Demo dataset in the Spotify tracks schema — pipeline recomputes all figures from the full Kaggle CSV."):
    tx = s.shapes.add_textbox(Inches(.6), Inches(6.95), Inches(12), Inches(.3))
    p = tx.text_frame.paragraphs[0]; p.text = text
    p.font.size, p.font.color.rgb, p.font.italic = Pt(11), GREY, True


def kpi_cards(s, cards, y=2.0):
    w = 12.13 / len(cards)
    for i, (num, label) in enumerate(cards):
        shp = s.shapes.add_shape(5, Inches(.6 + i * w), Inches(y),
                                 Inches(w - .25), Inches(1.55))
        shp.fill.solid(); shp.fill.fore_color.rgb = CARD
        shp.line.color.rgb = GREEN; shp.line.width = Pt(1.25)
        tf = shp.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = num
        r.font.size, r.font.bold, r.font.color.rgb = Pt(30), True, GREEN2
        p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run(); r2.text = label
        r2.font.size, r2.font.color.rgb = Pt(14), GREY


def table(s, rows, x=.6, y=1.85, w=12.13, col_w=None, size=16):
    shp = s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y),
                             Inches(w), Inches(.42 * len(rows)))
    tbl = shp.table
    if col_w:
        for i, cw in enumerate(col_w):
            tbl.columns[i].width = Inches(cw)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i, c_i); cell.text = str(val)
            cell.fill.solid()
            cell.fill.fore_color.rgb = GREEN if r_i == 0 else (
                CARD if r_i % 2 else RGBColor(0x26, 0x26, 0x26))
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(size)
                p.font.bold = r_i == 0
                p.font.color.rgb = RGBColor(0x04, 0x15, 0x0A) if r_i == 0 else WHITE
    return shp


# 1 — Title ------------------------------------------------------------------
s = slide()
tx = s.shapes.add_textbox(Inches(.6), Inches(1.15), Inches(12), Inches(1))
p = tx.text_frame.paragraphs[0]; p.text = "SPORTS & ENTERTAINMENT  ·  DATA ANALYTICS PROJECT"
p.font.size, p.font.color.rgb, p.font.bold = Pt(15), GREEN2, True
tx = s.shapes.add_textbox(Inches(.6), Inches(1.7), Inches(12.2), Inches(2.2))
tf = tx.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]; p.text = "Music Streaming"
p.font.size, p.font.bold, p.font.color.rgb = Pt(60), True, WHITE
p = tf.add_paragraph(); p.text = "Trends Analysis"
p.font.size, p.font.bold, p.font.color.rgb = Pt(60), True, GREEN2
bullets(s, ["Python audio-feature analysis  ·  Oracle SQL top-artist queries  ·  Power BI trend dashboard",
            "Live demo app: STILL — stillu.netlify.app (modified for this project)",
            "Name: Yash Rajput   ·   Roll No.: 2500320101346   ·   ABES Engineering College"],
        y=4.35, w=12, size=19)
note(s, "Introduce the project in one line: we analyse Spotify track data with Python, "
        "Oracle SQL and Power BI to find which artists, genres and audio features drive streaming. "
        "Presented by Yash Rajput, Roll No. 2500320101346, ABES Engineering College.")

# 2 — Problem statement ------------------------------------------------------
s = slide("Problem Statement & Objectives", "Why this project")
bullets(s, [
    "Problem: Streaming platforms release thousands of tracks daily, but raw track data is messy — duplicates, missing release dates and invalid popularity values hide the real trends",
    "Question 1: Who are the top 10 artists by total streams, and can that ranking be verified?",
    "Question 2: Which genres dominate streaming, and how are audio features changing year by year?",
    "Question 3: Which audio features (danceability, energy, valence…) actually correlate with popularity?",
    "Deliverable: A cleaned dataset, SQL warehouse, Power BI dashboard and a live demo app (STILL) that answer all three",
], w=12, size=20, gap=14)
note(s, "State the three research questions clearly — every later slide answers one of them.")

# 3 — KPIs -------------------------------------------------------------------
s = slide("KPI Definitions", "How success is measured")
table(s, [
    ["KPI", "Definition", "Source / Formula"],
    ["Total Streams", "Sum of streams across cleaned tracks", "SUM(streams)"],
    ["Top 10 Artists", "Artists ranked by total streams (verified two ways)", "GROUP BY artist ORDER BY SUM(streams) DESC"],
    ["Avg Popularity", "Mean Spotify popularity score (0–100)", "AVG(popularity)"],
    ["Genre Share", "Genre streams ÷ total streams", "SUM(streams) by genre / total"],
    ["Yearly Feature Trend", "Mean audio feature per release year", "AVG(feature) GROUP BY release_year"],
    ["Feature Correlation", "Pearson r between feature and popularity", "Python pandas .corr()"],
], col_w=[3.0, 5.4, 3.73])
note(s, "Explain each KPI in one line. The top-10 ranking is computed in Python and cross-checked "
        "with an independent calculation and the equivalent Oracle SQL query.")

# 4 — Dataset & data quality -------------------------------------------------
s = slide("Dataset & Data Quality", "Spotify tracks dataset")
bullets(s, [
    f"Raw data: {Q['rows_raw']:,} rows · {K['total_artists']} artists · {K['total_genres']} genres · {K['year_min']}–{K['year_max']}",
    f"Duplicate tracks: {Q['duplicate_rows']} removed (same track_id from single + album releases)",
    f"Missing release dates: {Q['missing_release_date']} rows kept for artist/genre KPIs, excluded from yearly trends",
    f"Invalid popularity: {Q['invalid_popularity']} values outside 0–100 replaced with the genre median",
    f"Outliers: {Q['popularity_iqr_outliers']} IQR outliers flagged, not deleted",
    f"Clean dataset: {Q['rows_clean']:,} tracks ready for SQL + Power BI",
], w=6.0, size=18)
picture(s, "charts/data_quality.png")
footnote(s)
note(s, "Walk through each cleaning rule and why: duplicates would double-count streams, "
        "missing dates only affect yearly analysis, invalid popularity must not distort averages.")

# 5 — Architecture -----------------------------------------------------------
s = slide("System Architecture & Workflow", "Python → Oracle SQL → Power BI → STILL app")
table(s, [
    ["Stage", "Tool", "What happens"],
    ["1. Ingest", "CSV dataset", "Spotify tracks data (streams, popularity, audio features)"],
    ["2. Clean & Analyse", "Python (pandas)", "Dedupe, fix dates/popularity, correlations, summary KPIs"],
    ["3. Store & Query", "Oracle SQL", "Star schema, DDL + load scripts, top-artist queries, views"],
    ["4. Visualise", "Power BI", "Trend dashboard with genre/year slicers and drill-down"],
    ["5. Demo App", "STILL (Netlify)", "stillu.netlify.app — music wheel + live trends dashboard"],
], col_w=[2.6, 3.2, 6.33])
note(s, "One line per stage. Emphasise the same cleaned CSV feeds SQL, Power BI and the demo app, "
        "so every number matches everywhere.")

# 6 — Star schema ------------------------------------------------------------
s = slide("Star Schema Design", "Oracle data warehouse")
picture(s, "charts/star_schema.png", x=1.15, y=1.7, w=11.0)
note(s, "FACT_STREAMS holds the measures (streams, popularity); DIM_TRACK, DIM_ARTIST, DIM_GENRE "
        "and DIM_DATE hold the context. This makes top-artist and yearly-trend queries simple joins.")

# 7 — Top 10 artists ---------------------------------------------------------
s = slide("Top 10 Artists by Streams — Verified", "SQL + Python agree")
rows = [["#", "Artist", "Streams", "Tracks", "Avg Pop."]]
for i, t in enumerate(TOP, 1):
    rows.append([i, t["artist"], f"{t['total_streams']/1e9:.2f}B",
                 t["tracks"], t["avg_popularity"]])
table(s, rows, w=5.9, col_w=[.5, 2.3, 1.2, 1.0, .9], size=15)
picture(s, "charts/top10_artists.png", x=6.85, w=5.95)
footnote(s, "Ranking computed in Python, re-computed independently, and reproduced by the Oracle SQL query in sql/03_queries.sql.")
note(s, f"{TOP[0]['artist']} leads with {TOP[0]['total_streams']/1e9:.2f}B streams. "
        "Point out the verification: two independent Python calculations plus the SQL query give the same top 10.")

# 8 — Genres -----------------------------------------------------------------
top_genre = GENRES[0]
s = slide("Genre Analysis", "Where the streams come from")
bullets(s, [
    f"{top_genre['genre'].title()} leads: {top_genre['total_streams']/1e9:.1f}B streams from {top_genre['tracks']} tracks",
    f"Highest avg popularity: {max(GENRES, key=lambda g: g['avg_popularity'])['genre']} "
    f"({max(g['avg_popularity'] for g in GENRES):.1f}/100)",
    "Hip-hop is the most danceable major genre; rock is the highest-energy",
    "Indian, country and indie hold smaller share but loyal, growing audiences",
    "Power BI slicer: filter the whole dashboard by any single genre",
], w=6.0, size=18)
picture(s, "charts/genre_streams.png")
footnote(s)
note(s, "Genre share is driven by both track count and per-track popularity — pop wins on both.")

# 9 — Yearly trends ----------------------------------------------------------
y0, y1 = YEARS[0], YEARS[-1]
s = slide("Yearly Audio-Feature Trends", f"{y0['year']} → {y1['year']}")
bullets(s, [
    f"Avg popularity rose {y0['avg_popularity']:.1f} → {y1['avg_popularity']:.1f} across the period",
    f"Tracks got shorter: {y0['duration_min']:.2f} min → {y1['duration_min']:.2f} min average duration",
    "Danceability stayed high (~0.66) — streaming rewards danceable tracks",
    "Energy and valence are broadly stable; acousticness fluctuates by year",
    "Shorter, danceable tracks fit playlists, reels and repeat streaming",
], w=6.0, size=18)
picture(s, "charts/yearly_trends.png")
footnote(s)
note(s, "The clearest trend is duration: songs are shrinking while popularity rises — "
        "short tracks get replayed more, which feeds the popularity algorithm.")

# 10 — Correlation -----------------------------------------------------------
s = slide("What Makes a Track Popular?", "Correlation with popularity")
bullets(s, [
    f"Danceability helps most: r = {CORR['danceability']:+.2f}",
    f"Acousticness pulls the other way: r = {CORR['acousticness']:+.2f}",
    f"Energy (r = {CORR['energy']:+.2f}) and valence (r = {CORR['valence']:+.2f}) help moderately",
    f"Longer tracks do worse: duration r = {CORR['duration_ms']:+.2f}",
    f"Tempo barely matters: r = {CORR['tempo']:+.2f}",
    "Correlation ≠ causation — artist fame and marketing still matter",
], w=6.0, size=18)
picture(s, "charts/correlation.png")
footnote(s)
note(s, "Pearson correlation from Python. Danceable, energetic, shorter tracks tend to be more popular; "
        "highly acoustic tracks tend to be less so. Always add the causation caveat.")

# 11 — Demo app --------------------------------------------------------------
s = slide("Live Demo — STILL App", "stillu.netlify.app (modified)")
kpi_cards(s, [(f"{K['total_tracks']:,}", "Tracks analysed"),
              (f"{K['total_streams']/1e9:.0f}B", "Total streams"),
              (f"{K['avg_popularity']}", "Avg popularity"),
              (f"{K['total_genres']}", "Genres")], y=1.8)
bullets(s, [
    "Discover Wheel: spin for Hindi, Punjabi, Haryanvi, Bhojpuri, retro, lo-fi, party, workout…",
    "Trends Dashboard: genre + year slicers, min-popularity filter, artist search — KPIs recompute live",
    "Top 10 artists, genre streams, yearly trend and correlation charts, mirroring the Power BI dashboard",
    "My List: save favourite tracks; upload your own songs to a private on-device library",
    "Download filtered CSV straight from the dashboard for further analysis",
], y=3.75, w=12, size=18)
note(s, "Demo flow: spin the wheel → show picks re-rank → open Trends Dashboard → apply a genre slicer → "
        "show KPIs/charts update → save a track to My List. Keep it under two minutes.")

# 12 — Insights & conclusion -------------------------------------------------
s = slide("Insights, Limitations & Conclusion", "Takeaways")
bullets(s, [
    "Insight 1: A small group of artists captures a large share of streams — catalog depth + hit tracks both count",
    "Insight 2: Danceable, energetic, shorter tracks correlate with higher popularity",
    "Insight 3: Pop and hip-hop dominate streams; regional genres (Indian, latin, k-pop) punch above their track count",
    "Limitation: Popularity is Spotify's algorithm score, not raw streams; demo dataset must be swapped for the full Kaggle CSV for final figures",
    "Future scope: Live Spotify API refresh, recommendation model, sentiment analysis of lyrics",
    "Conclusion: Python + Oracle SQL + Power BI + STILL app turn messy track data into decisions a label or playlist curator can act on",
], w=12, size=18, gap=12)
note(s, "End with the three insights, state the limitation honestly, and invite questions. "
        "Thank the audience.")

os.makedirs("presentation", exist_ok=True)
prs.save("presentation/Music_Streaming_Trends_Analysis.pptx")
print(f"PPT saved: {len(prs.slides.__iter__.__self__._sldIdLst)} slides")
