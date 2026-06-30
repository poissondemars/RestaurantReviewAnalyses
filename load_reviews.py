import os
import sys
import pandas as pd
import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import execute_values

load_dotenv()


REQUIRED_COLUMNS = {
    "restaurant_name",
    "review_text",
    "review_rating",
    "review_datetime_utc",
}


def validate_csv(df: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    if df.empty:
        raise ValueError("CSV file is empty.")

    if df["restaurant_name"].isnull().any():
        raise ValueError("restaurant_name cannot be empty.")

    empty_text = df["review_text"].isnull().sum()
    if empty_text:
        raise ValueError(f"{empty_text} rows have empty review_text — run clean_reviews.py first.")

    if not df["review_rating"].between(1, 5).all():
        raise ValueError("review_rating must be between 1 and 5.")


def get_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "restaurant_reviews"),
        user=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD", "postgres"),
    )


def create_tables(conn) -> None:
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS restaurants (
                restaurant_id SERIAL PRIMARY KEY,
                name TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT NOW()
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS reviews_raw (
                review_id SERIAL PRIMARY KEY,
                restaurant_id INTEGER,
                review_text TEXT,
                rating REAL,
                review_date DATE,
                created_at TIMESTAMP DEFAULT NOW(),
                CONSTRAINT fk_reviews_raw_restaurants
                FOREIGN KEY (restaurant_id) REFERENCES restaurants(restaurant_id)
            );
        """)

    conn.commit()


def insert_restaurants(conn, df: pd.DataFrame) -> None:
    restaurants = (
        df[["restaurant_name"]]
        .drop_duplicates()
        .rename(columns={"restaurant_name": "name"})
    )

    with conn.cursor() as cur:
        execute_values(
            cur,
            "INSERT INTO restaurants (name) VALUES %s ON CONFLICT (name) DO NOTHING;",
            list(restaurants.itertuples(index=False, name=None)),
        )

    conn.commit()


def get_restaurant_id_map(conn) -> dict:
    with conn.cursor() as cur:
        cur.execute("SELECT restaurant_id, name FROM restaurants;")
        rows = cur.fetchall()

    return {name: restaurant_id for restaurant_id, name in rows}


def insert_reviews(conn, df: pd.DataFrame) -> None:
    restaurant_map = get_restaurant_id_map(conn)

    review_rows = []
    for _, row in df.iterrows():
        restaurant_id = restaurant_map.get(row["restaurant_name"])
        if restaurant_id is None:
            raise ValueError(f"Restaurant not found in DB: {row['restaurant_name']}")
        review_rows.append((
            restaurant_id,
            row["review_text"],
            int(row["rating"]),
            row["review_date"],
        ))

    with conn.cursor() as cur:
        execute_values(
            cur,
            "INSERT INTO reviews_raw (restaurant_id, review_text, rating, review_date) VALUES %s;",
            review_rows,
        )

    conn.commit()


def main(csv_path: str) -> None:
    df = pd.read_csv(csv_path)

    df["review_rating"] = pd.to_numeric(df["review_rating"], errors="coerce")
    df["review_datetime_utc"] = pd.to_datetime(df["review_datetime_utc"], errors="coerce").dt.date

    validate_csv(df)

    df = df.rename(columns={"review_rating": "rating", "review_datetime_utc": "review_date"})

    conn = get_connection()
    try:
        create_tables(conn)
        insert_restaurants(conn, df)
        insert_reviews(conn, df)
        print(f"Loaded {len(df)} reviews successfully.")
    finally:
        conn.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python load_reviews.py data/cleaned_reviews.csv")
        sys.exit(1)

    main(sys.argv[1])
