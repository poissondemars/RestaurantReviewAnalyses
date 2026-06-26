CREATE TABLE reviews_clean (
    review_id INTEGER PRIMARY KEY,
    restaurant_id INTEGER,
    clean_text TEXT,
    rating REAL,
    sentiment_score REAL,
    sentiment_label TEXT,
    complaint_category TEXT,
    severity_score REAL,
    processed_at TIMESTAMP,
    CONSTRAINT fk_reviews_clean_reviews
    FOREIGN KEY (review_id) REFERENCES reviews_raw(review_id),
    CONSTRAINT fk_reviews_clean_restaurants
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(restaurant_id)
);