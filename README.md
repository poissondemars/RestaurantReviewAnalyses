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

## Phase 2: 