# E-commerce Data Engineer Technical Test (Marketshade)

This repository contains:

1) **Scrapy + Playwright spiders** for:
- `jumia.co.ke`
- `masoko.com`
- `phoneplacekenya.com`
- `laptopclinic.co.ke` (baseline)

2) A **central PostgreSQL** database for storing all scraped product rows.

3) A **mock price comparison tool in Apache Superset** (run locally via Docker) that enables comparisons of 
   Jumia / Masoko / Phone Place Kenya prices against LaptopClinic prices.

> Note: The spiders are defensive and include JSON-LD parsing fallbacks, but e-commerce sites do change HTML frequently. 
> If a site updates markup, adjust the CSS selectors in the relevant spider.

---

## Quickstart (recommended): Docker Compose

### 1) Start Postgres + Scraper + Superset

```bash
docker compose up --build
```

Services:
- Postgres: `localhost:5432`
- PgAdmin: `localhost:5050` (login `admin@example.com` / `admin`)
- Superset: `localhost:8088` (login `admin` / `admin`)

### 2) Run the scrapers

The `scraper` container runs `python run_spiders.py` by default, which runs:
1. LaptopClinic
2. Jumia
3. Masoko
4. PhonePlaceKenya

If you want to run manually:

```bash
docker compose exec scraper scrapy crawl laptopclinic
docker compose exec scraper scrapy crawl jumia
docker compose exec scraper scrapy crawl masoko
docker compose exec scraper scrapy crawl phoneplacekenya
```

---

## Database schema

All rows are stored in a single table: **`products`**.

Important columns for Superset comparisons:
- `source` (one of: `laptopclinic`, `jumia`, `masoko`, `phoneplacekenya`)
- `title`
- `price`
- `currency`
- `url`
- `match_key` (normalized title tokens; used to group the *same* item across shops)
- `timestamp`

---

## Superset: build a mock price comparison

### 1) Add the Postgres database connection

In Superset:
- **Settings → Database Connections → + Database**
- Engine: **PostgreSQL**
- SQLAlchemy URI:

```
postgresql+psycopg2://ecom_user:ecom_password@db:5432/ecom_db
```

### 2) Add dataset

- **Data → Datasets → + Dataset**
- Database: the Postgres connection created above
- Schema: `public`
- Table: `products`

### 3) Create a comparison dataset (recommended SQL)

In Superset **SQL Lab**, create a virtual dataset using this query:

```sql
WITH baseline AS (
  SELECT match_key,
         MAX(title) AS laptopclinic_title,
         MAX(price) AS laptopclinic_price
  FROM products
  WHERE source = 'laptopclinic'
  GROUP BY match_key
), competitors AS (
  SELECT match_key,
         source,
         MAX(title) AS competitor_title,
         MAX(price) AS competitor_price
  FROM products
  WHERE source IN ('jumia','masoko','phoneplacekenya')
  GROUP BY match_key, source
)
SELECT
  c.source,
  COALESCE(c.competitor_title, b.laptopclinic_title) AS product_title,
  c.competitor_price,
  b.laptopclinic_price,
  (c.competitor_price - b.laptopclinic_price) AS price_diff,
  CASE
    WHEN b.laptopclinic_price IS NULL OR b.laptopclinic_price = 0 THEN NULL
    ELSE 100.0 * (c.competitor_price - b.laptopclinic_price) / b.laptopclinic_price
  END AS price_diff_pct
FROM competitors c
LEFT JOIN baseline b
  ON b.match_key = c.match_key
WHERE b.laptopclinic_price IS NOT NULL;
```

### 4) Recommended charts

- **Table** (group by `source`, show `product_title`, `competitor_price`, `laptopclinic_price`, `price_diff`)
- **Bar chart**: Avg `price_diff` by `source`
- **Histogram**: `price_diff_pct` distribution

---

## Running without Docker (optional)

### 1) Install Python deps

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

### 2) Provide DB connection

Set these environment variables (or use a `.env` file):

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=ecom_db
export DB_USER=ecom_user
export DB_PASSWORD=ecom_password
```

### 3) Run spiders

```bash
python run_spiders.py -o output
```

---

## Notes / Assumptions

- Prices are stored as float values in `price` and treated as KES (`currency='KES'`).
- `match_key` is a best-effort normalization of the first ~10 tokens of the title.
  If you need better matching (brand + model extraction), extend `_make_match_key()` in `pipelines.py`.

