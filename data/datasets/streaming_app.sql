-- Streaming App Dataset: subscribers, plans, artists, tracks, streams

CREATE TABLE plans (
    plan_id INTEGER PRIMARY KEY,
    plan_name VARCHAR NOT NULL,
    monthly_fee DECIMAL(5, 2) NOT NULL,
    max_streams INTEGER NOT NULL
);

CREATE TABLE subscribers (
    user_id INTEGER PRIMARY KEY,
    username VARCHAR NOT NULL,
    country VARCHAR NOT NULL,
    plan_id INTEGER REFERENCES plans(plan_id),
    join_date DATE NOT NULL
);

CREATE TABLE artists (
    artist_id INTEGER PRIMARY KEY,
    artist_name VARCHAR NOT NULL,
    genre VARCHAR NOT NULL
);

CREATE TABLE tracks (
    track_id INTEGER PRIMARY KEY,
    title VARCHAR NOT NULL,
    artist_id INTEGER REFERENCES artists(artist_id),
    duration_seconds INTEGER NOT NULL,
    release_year INTEGER NOT NULL
);

CREATE TABLE streams (
    stream_id BIGINT PRIMARY KEY,
    user_id INTEGER REFERENCES subscribers(user_id),
    track_id INTEGER REFERENCES tracks(track_id),
    streamed_at TIMESTAMP NOT NULL,
    played_duration_seconds INTEGER NOT NULL
);

-- Seed Data
INSERT INTO plans VALUES
(1, 'Free', 0.00, 1),
(2, 'Premium Individual', 9.99, 1),
(3, 'Family Tier', 15.99, 5);

INSERT INTO subscribers VALUES
(1, 'sound_wave', 'US', 2, '2022-01-01'),
(2, 'beat_drop', 'IN', 1, '2022-02-15'),
(3, 'melody_hub', 'UK', 2, '2022-03-10'),
(4, 'vinyl_lover', 'DE', 3, '2022-04-05'),
(5, 'synth_fan', 'US', 1, '2022-05-20');

INSERT INTO artists VALUES
(10, 'Luna Horizon', 'Electronic / Synth'),
(20, 'The Velvet Echoes', 'Indie Rock'),
(30, 'Kabir & The Pulse', 'Acoustic / World'),
(40, 'Echo Valley', 'Ambient / Chill');

INSERT INTO tracks VALUES
(1001, 'Midnight Circuit', 10, 210, 2022),
(1002, 'Neon Rain', 10, 195, 2023),
(1003, 'Shadows of You', 20, 245, 2021),
(1004, 'Golden Sunsets', 30, 180, 2022),
(1005, 'Monsoon Chai', 30, 220, 2023),
(1006, 'Deep Sleep Frequencies', 40, 480, 2020);

INSERT INTO streams VALUES
(1, 1, 1001, '2023-08-01 08:30:00', 210),
(2, 1, 1002, '2023-08-01 08:35:00', 195),
(3, 2, 1004, '2023-08-01 09:00:00', 180),
(4, 3, 1003, '2023-08-01 09:15:00', 245),
(5, 1, 1001, '2023-08-02 10:00:00', 210),
(6, 4, 1005, '2023-08-02 11:30:00', 220),
(7, 5, 1006, '2023-08-02 14:00:00', 480),
(8, 2, 1005, '2023-08-03 16:45:00', 220),
(9, 3, 1002, '2023-08-03 18:20:00', 195),
(10, 1, 1003, '2023-08-04 20:10:00', 245);
