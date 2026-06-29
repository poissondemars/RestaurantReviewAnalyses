## Phase 1: Scrape restaurant for reviews
### Scraper
https://scraper.systems/googleReviews

### Output format
```csv
restaurant_name,review_text,rating,review_date
Pizza Roma,"Food was good but service was very slow",3,2025-06-01
```

## Parse JSON
```bash
jq '.data[0].name' <JSON_file>
jq '.data[0].reviews_data' <JSON_file>
jq '.data[0].reviews_data | length' <JSON_file>

## Phase 2: 