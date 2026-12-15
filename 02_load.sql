-- =====================================================================
-- Load: data/spotify_tracks_clean.csv -> staging -> star schema
-- Step 1 (SQL*Loader, from the project root):
--   sqlldr user/pass control=sql/load_tracks.ctl
-- or use SQL Developer: right-click stg_tracks -> Import Data -> CSV.
-- Step 2: run the INSERTs below.
-- =====================================================================

INSERT INTO dim_genre (genre_name)
SELECT DISTINCT genre FROM stg_tracks;

INSERT INTO dim_artist (artist_name, primary_genre)
SELECT artist, MIN(genre) FROM stg_tracks GROUP BY artist;

INSERT INTO dim_date (release_date, release_year, release_month)
SELECT DISTINCT release_date,
       EXTRACT(YEAR FROM release_date),
       EXTRACT(MONTH FROM release_date)
FROM stg_tracks
WHERE release_date IS NOT NULL;

INSERT INTO dim_track (track_id, track_name, explicit, danceability, energy,
                       valence, acousticness, speechiness, tempo)
SELECT track_id, track_name,
       CASE WHEN LOWER(explicit) IN ('true','1') THEN 1 ELSE 0 END,
       danceability, energy, valence, acousticness, speechiness, tempo
FROM stg_tracks;

INSERT INTO fact_streams (track_key, artist_key, genre_key, date_key,
                          streams, popularity, duration_ms)
SELECT t.track_key, a.artist_key, g.genre_key, d.date_key,
       s.streams, s.popularity, s.duration_ms
FROM stg_tracks s
JOIN dim_track  t ON t.track_id    = s.track_id
JOIN dim_artist a ON a.artist_name = s.artist
JOIN dim_genre  g ON g.genre_name  = s.genre
LEFT JOIN dim_date d ON d.release_date = s.release_date;

COMMIT;

-- Row-count check: fact rows must equal cleaned CSV rows
SELECT (SELECT COUNT(*) FROM stg_tracks)   AS staging_rows,
       (SELECT COUNT(*) FROM fact_streams) AS fact_rows
FROM dual;
