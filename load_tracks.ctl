-- SQL*Loader control file: sqlldr user/pass control=sql/load_tracks.ctl
OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/spotify_tracks_clean.csv'
INTO TABLE stg_tracks
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  track_id,
  track_name,
  artist,
  genre,
  release_date DATE "YYYY-MM-DD",
  release_year,
  streams,
  popularity,
  danceability,
  energy,
  valence,
  acousticness,
  speechiness,
  tempo,
  duration_ms,
  explicit,
  has_release_date FILLER,
  popularity_outlier FILLER
)
