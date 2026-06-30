## Phase 1: Scrape restaurant reviews
### Scraper
https://scraper.systems/googleReviews

### Output format
Raw CSV with columns including `name`, `review_text`, `review_rating`, `review_datetime_utc`.

## Parse JSON
```bash
jq '.data[0].name' <JSON_file>
jq '.data[0].reviews_data' <JSON_file>
jq '.data[0].reviews_data | length' <JSON_file>
```

## Phase 2: Clean

```bash
python clean_reviews.py <input.csv> <output.csv>
# optionally strip emojis:
python clean_reviews.py <input.csv> <output.csv> --remove-emojis
```

Cleaning steps:
- Select and rename relevant columns (`name` → `restaurant_name`)
- Normalize restaurant names (strip whitespace, title-case)
- Lowercase review text, collapse extra whitespace
- Drop empty reviews
- Remove duplicate `(restaurant_name, review_text)` pairs

Output: CSV with exactly 4 columns: `restaurant_name`, `review_text`, `review_rating`, `review_datetime_utc`.

## Phase 3: Load

```bash
python load_reviews.py <cleaned.csv>
```

Validates the cleaned CSV and inserts into PostgreSQL (`restaurants` and `reviews_raw` tables).

Configure the DB connection via environment variables (see `.env`):
```
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=restaurant_reviews
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
```

## Phase 4: Sentiment Analysis

```bash
python analyze_sentiment.py
```

Reads all unprocessed reviews from `reviews_raw`, scores each with TextBlob polarity, and writes results to `reviews_clean`.

Sentiment labels:
- `score > 0.2` → **positive**
- `-0.2 to 0.2` → **neutral**
- `score < -0.2` → **negative**

The script is safe to re-run — it only processes reviews not yet in `reviews_clean`.

## Connecting to PostgreSQL

```bash
psql -h localhost -p 5432 -U postgres -d restaurant_reviews
```

Or with a connection string:

```bash
psql postgresql://postgres:postgres@localhost:5432/restaurant_reviews
```

Using credentials from `.env`:

```bash
export $(grep -v '^#' .env | xargs) && psql -h $POSTGRES_HOST -U $POSTGRES_USER -d $POSTGRES_DB
```

Useful psql commands:
- `\dt` — list tables
- `\d <table>` — describe a table
- `\q` — quit
