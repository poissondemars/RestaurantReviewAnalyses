CREATE TABLE reviews_raw (
    review_id INTEGER PRIMARY KEY,
    restaurant_id INTEGER,
    review_text TEXT,
    rating REAL,
    review_date TIMESTAMP,
    created_at TIMESTAMP,
    CONSTRAINT fk_reviews_raw_restaurants
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(restaurant_id)
);