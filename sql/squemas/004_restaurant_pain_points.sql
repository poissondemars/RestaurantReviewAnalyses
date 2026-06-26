CREATE TABLE restaurant_pain_points (
    restaurant_id INTEGER,
    complaint_category TEXT,
    complaint_count INTEGER,
    avg_severity REAL,
    weighted_score REAL,
    example_reviews TEXT,
    PRIMARY KEY (restaurant_id, complaint_category),
    CONSTRAINT fk_restaurant_pain_points_restaurants
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(restaurant_id)
);