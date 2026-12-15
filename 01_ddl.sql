-- =====================================================================
-- Music Streaming Trends Analysis -- Oracle DDL (star schema)
-- Run order: 01_ddl.sql -> 02_load.sql -> 03_queries.sql -> 04_views.sql
-- =====================================================================

-- Staging table: receives the cleaned CSV exactly as Python produced it
CREATE TABLE stg_tracks (
    track_id       VARCHAR2(50),
    track_name     VARCHAR2(300),
    artist         VARCHAR2(200),
    genre          VARCHAR2(60),
    release_date   DATE,
    release_year   NUMBER(4),
    streams        NUMBER(15),
    popularity     NUMBER(5,1),
    danceability   NUMBER(5,3),
    energy         NUMBER(5,3),
    valence        NUMBER(5,3),
    acousticness   NUMBER(5,3),
    speechiness    NUMBER(5,3),
    tempo          NUMBER(6,1),
    duration_ms    NUMBER(10),
    explicit       VARCHAR2(10)
);

-- Dimensions ------------------------------------------------------------
CREATE TABLE dim_genre (
    genre_key   NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    genre_name  VARCHAR2(60) NOT NULL UNIQUE
);

CREATE TABLE dim_artist (
    artist_key    NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    artist_name   VARCHAR2(200) NOT NULL UNIQUE,
    primary_genre VARCHAR2(60)
);

CREATE TABLE dim_date (
    date_key     NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    release_date DATE NOT NULL UNIQUE,
    release_year NUMBER(4) NOT NULL,
    release_month NUMBER(2) NOT NULL
);

CREATE TABLE dim_track (
    track_key       NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    track_id        VARCHAR2(50) NOT NULL UNIQUE,
    track_name      VARCHAR2(300),
    explicit        NUMBER(1) DEFAULT 0,
    danceability    NUMBER(5,3),
    energy          NUMBER(5,3),
    valence         NUMBER(5,3),
    acousticness    NUMBER(5,3),
    speechiness     NUMBER(5,3),
    tempo           NUMBER(6,1)
);

-- Fact ------------------------------------------------------------------
CREATE TABLE fact_streams (
    track_key    NUMBER NOT NULL REFERENCES dim_track(track_key),
    artist_key   NUMBER NOT NULL REFERENCES dim_artist(artist_key),
    genre_key    NUMBER NOT NULL REFERENCES dim_genre(genre_key),
    date_key     NUMBER REFERENCES dim_date(date_key),  -- NULL = missing release date
    streams      NUMBER(15) NOT NULL,
    popularity   NUMBER(5,1) CHECK (popularity BETWEEN 0 AND 100),
    duration_ms  NUMBER(10),
    CONSTRAINT pk_fact_streams PRIMARY KEY (track_key)
);

CREATE INDEX idx_fact_artist ON fact_streams(artist_key);
CREATE INDEX idx_fact_genre  ON fact_streams(genre_key);
CREATE INDEX idx_fact_date   ON fact_streams(date_key);
