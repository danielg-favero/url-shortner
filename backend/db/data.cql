-- Create a keyspace
CREATE KEYSPACE IF NOT EXISTS url_shortner WITH REPLICATION = { 'class' : 'SimpleStrategy', 'replication_factor' : '1' };

-- Create a urls table
CREATE TABLE IF NOT EXISTS url_shortner.urls (
    id UUID PRIMARY KEY,
    shortcode text,
    long_url text,
    created_at timestamp
);

-- Create a counters table
CREATE TABLE IF NOT EXISTS url_shortner.counters (
    name text PRIMARY KEY,
    value counter
);