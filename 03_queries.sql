-- =====================================================================
-- Music Streaming Trends Analysis -- analysis queries (Oracle)
-- =====================================================================

-- Q1. TOP 10 ARTISTS BY TOTAL STREAMS (the verified headline query)
SELECT a.artist_name,
       COUNT(*)                 AS tracks,
       SUM(f.streams)           AS total_streams,
       ROUND(AVG(f.popularity),1) AS avg_popularity
FROM fact_streams f
JOIN dim_artist a ON a.artist_key = f.artist_key
GROUP BY a.artist_name
ORDER BY total_streams DESC
FETCH FIRST 10 ROWS ONLY;

-- Q2. Genre leaderboard with stream share %
SELECT g.genre_name,
       COUNT(*)        AS tracks,
       SUM(f.streams)  AS total_streams,
       ROUND(100 * SUM(f.streams) / SUM(SUM(f.streams)) OVER (), 2) AS stream_share_pct,
       ROUND(AVG(f.popularity),1) AS avg_popularity
FROM fact_streams f
JOIN dim_genre g ON g.genre_key = f.genre_key
GROUP BY g.genre_name
ORDER BY total_streams DESC;

-- Q3. Yearly audio-feature trends (missing release dates excluded)
SELECT d.release_year,
       COUNT(*)                    AS tracks,
       ROUND(AVG(f.popularity),1)  AS avg_popularity,
       ROUND(AVG(t.danceability),3) AS avg_danceability,
       ROUND(AVG(t.energy),3)       AS avg_energy,
       ROUND(AVG(t.valence),3)      AS avg_valence,
       ROUND(AVG(t.acousticness),3) AS avg_acousticness,
       ROUND(AVG(f.duration_ms)/60000,2) AS avg_duration_min
FROM fact_streams f
JOIN dim_date  d ON d.date_key  = f.date_key
JOIN dim_track t ON t.track_key = f.track_key
GROUP BY d.release_year
ORDER BY d.release_year;

-- Q4. Top track per genre (window function / drill-down)
SELECT genre_name, track_name, artist_name, streams
FROM (
    SELECT g.genre_name, t.track_name, a.artist_name, f.streams,
           RANK() OVER (PARTITION BY g.genre_name ORDER BY f.streams DESC) AS rnk
    FROM fact_streams f
    JOIN dim_genre  g ON g.genre_key  = f.genre_key
    JOIN dim_track  t ON t.track_key  = f.track_key
    JOIN dim_artist a ON a.artist_key = f.artist_key
)
WHERE rnk = 1
ORDER BY streams DESC;

-- Q5. Popularity tiers: do audio features differ for hit tracks?
SELECT CASE WHEN f.popularity >= 80 THEN 'Hit (80-100)'
            WHEN f.popularity >= 60 THEN 'Popular (60-79)'
            ELSE 'Niche (<60)' END AS tier,
       COUNT(*) AS tracks,
       ROUND(AVG(t.danceability),3) AS avg_danceability,
       ROUND(AVG(t.energy),3)       AS avg_energy,
       ROUND(AVG(t.acousticness),3) AS avg_acousticness,
       ROUND(AVG(f.duration_ms)/60000,2) AS avg_duration_min
FROM fact_streams f
JOIN dim_track t ON t.track_key = f.track_key
GROUP BY CASE WHEN f.popularity >= 80 THEN 'Hit (80-100)'
              WHEN f.popularity >= 60 THEN 'Popular (60-79)'
              ELSE 'Niche (<60)' END;

-- Q6. Data-quality checks (run against staging before load)
SELECT COUNT(*) - COUNT(DISTINCT track_id)        AS duplicate_tracks,
       SUM(CASE WHEN release_date IS NULL THEN 1 ELSE 0 END) AS missing_release_dates,
       SUM(CASE WHEN popularity NOT BETWEEN 0 AND 100 THEN 1 ELSE 0 END) AS invalid_popularity
FROM stg_tracks;
