CREATE TABLE matches (
    match_id VARCHAR(50) PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'CREATED'
);

CREATE TABLE match_players (
    match_id VARCHAR(50) REFERENCES matches(match_id),
    user_id VARCHAR(50),
    PRIMARY KEY (match_id, user_id)
);

CREATE TABLE outbox_events (
    id SERIAL PRIMARY KEY,
    aggregate_id VARCHAR(50),
    event_type VARCHAR(50),
    payload JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed BOOLEAN DEFAULT FALSE
);