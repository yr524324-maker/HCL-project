-- =====================================================================
-- Views consumed by Power BI (connect Power BI to these, not raw tables)
-- =====================================================================

CREATE OR REPLACE VIEW vw_top_artists AS
SELECT a.artist_name,
       COUNT(*)                   AS tracks,
       SUM(f.streams)             AS total_streams,
       ROUND(AVG(f.popularity),1) AS avg_popularity
FROM fact_streams f
JOIN dim_artist a ON a.artist_key = f.artist_key
GROUP BY a.artist_name;

CREATE OR REPLACE VIEW vw_genre_trends AS
SELECT g.genre_name,
       COUNT(*)                   AS tracks,
       SUM(f.streams)             AS total_streams,
       ROUND(AVG(f.popularity),1) AS avg_popularity,
       ROUND(AVG(t.danceability),3) AS avg_danceability,
       ROUND(AVG(t.energy),3)       AS avg_energy
FROM fact_streams f
JOIN dim_genre g ON g.genre_key = f.genre_key
JOIN dim_track t ON t.track_key = f.track_key
GROUP BY g.genre_name;

CREATE OR REPLACE VIEW vw_yearly_trends AS
SELECT d.release_year,
       COUNT(*)                     AS tracks,
       SUM(f.streams)               AS total_streams,
       ROUND(AVG(f.popularity),1)   AS avg_popularity,
       ROUND(AVG(t.danceability),3) AS avg_danceability,
       ROUND(AVG(t.energy),3)       AS avg_energy,
       ROUND(AVG(t.valence),3)      AS avg_valence,
       ROUND(AVG(t.acousticness),3) AS avg_acousticness,
       ROUND(AVG(f.duration_ms)/60000,2) AS avg_duration_min
FROM fact_streams f
JOIN dim_date  d ON d.date_key  = f.date_key
JOIN dim_track t ON t.track_key = f.track_key
GROUP BY d.release_year;

-- Flat track-level view for Power BI slicers + drill-down to track
CREATE OR REPLACE VIEW vw_tracks_flat AS
SELECT t.track_id, t.track_name, a.artist_name, g.genre_name,
       d.release_date, d.release_year,
       f.streams, f.popularity, f.duration_ms,
       t.danceability, t.energy, t.valence, t.acousticness,
       t.speechiness, t.tempo, t.explicit
FROM fact_streams f
JOIN dim_track  t ON t.track_key  = f.track_key
JOIN dim_artist a ON a.artist_key = f.artist_key
JOIN dim_genre  g ON g.genre_key  = f.genre_key
LEFT JOIN dim_date d ON d.date_key = f.date_key;
