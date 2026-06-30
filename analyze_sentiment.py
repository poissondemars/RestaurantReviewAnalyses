import os
import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import execute_values
from textblob import TextBlob

load_dotenv()


def get_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "restaurant_reviews"),
        user=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD", "postgres"),
    )


def create_table(conn) -> None:
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS reviews_clean (
                review_id INTEGER PRIMARY KEY,
                restaurant_id INTEGER,
                clean_text TEXT,
                rating REAL,
                sentiment_score REAL,
                sentiment_label TEXT,
                complaint_category TEXT,
                severity_score REAL,
                processed_at TIMESTAMP DEFAULT NOW(),
                CONSTRAINT fk_reviews_clean_reviews
                    FOREIGN KEY (review_id) REFERENCES reviews_raw(review_id),
                CONSTRAINT fk_reviews_clean_restaurants
                    FOREIGN KEY (restaurant_id) REFERENCES restaurants(restaurant_id)
            );
        """)
    conn.commit()


def fetch_unprocessed(conn) -> list[tuple]:
    with conn.cursor() as cur:
        cur.execute("""
            SELECT r.review_id, r.restaurant_id, r.review_text, r.rating
            FROM reviews_raw r
            LEFT JOIN reviews_clean c ON r.review_id = c.review_id
            WHERE c.review_id IS NULL;
        """)
        return cur.fetchall()


def sentiment_label(score: float) -> str:
    if score > 0.2:
        return "positive"
    if score < -0.2:
        return "negative"
    return "neutral"


def analyze(conn, rows: list[tuple]) -> None:
    records = []
    for review_id, restaurant_id, review_text, rating in rows:
        score = TextBlob(review_text).sentiment.polarity
        records.append((
            review_id,
            restaurant_id,
            review_text,
            rating,
            score,
            sentiment_label(score),
            None,   # complaint_category — future step
            None,   # severity_score — future step
        ))

    with conn.cursor() as cur:
        execute_values(
            cur,
            """
            INSERT INTO reviews_clean
                (review_id, restaurant_id, clean_text, rating,
                 sentiment_score, sentiment_label, complaint_category, severity_score)
            VALUES %s;
            """,
            records,
        )
    conn.commit()


def main() -> None:
    conn = get_connection()
    try:
        create_table(conn)
        rows = fetch_unprocessed(conn)

        if not rows:
            print("No unprocessed reviews found.")
            return

        analyze(conn, rows)
        print(f"Processed {len(rows)} reviews.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
