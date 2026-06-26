CREATE TABLE restaurants (
    restaurant_id INTEGER PRIMARY KEY,
    name TEXT,
    address TEXT,
    city TEXT,
    rating REAL,
    review_count INTEGER,
    source TEXT,
    created_at TIMESTAMP
);