# Streamoid Product Catalog API

A backend service for uploading, validating, and querying seller product catalogs.

## Tech Stack

- **Python 3.11** + **FastAPI**
- **SQLite** (via SQLAlchemy ORM)
- **Pytest** for unit and integration tests
- **Docker** / Docker Compose for containerised deployment

## Project Structure

```
.
├── app/
│   ├── main.py          # FastAPI app entry point
│   ├── database.py      # SQLAlchemy engine & session
│   ├── models.py        # ORM models
│   ├── schemas.py       # Pydantic request/response schemas
│   ├── crud.py          # Database operations
│   ├── csv_handler.py   # CSV parsing & validation logic
│   └── routers/
│       └── products.py  # Route definitions
├── tests/
│   ├── test_csv_handler.py   # Unit tests for parsing/validation
│   └── test_api.py           # Integration tests for all endpoints
├── sample_products.csv
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

---

## Setup & Running

### Option 1 — Local (Python venv)

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
uvicorn app.main:app --reload --port 8000
```

The API is now available at `http://localhost:8000`.  
Interactive docs: `http://localhost:8000/docs`

### Option 2 — Docker Compose

```bash
docker compose up --build
```

The SQLite database is persisted in a local `./data/` volume.

---

## Running Tests

```bash
pytest -v
```

Tests use an **in-memory SQLite database** so they are fully isolated and leave no files behind.

---

## API Documentation

### POST `/upload`

Upload a CSV file of products. Each row is validated; valid rows are stored, invalid rows are reported.

**Validation rules:**
- `sku`, `name`, `brand`, `mrp`, `price` must be present and non-empty.
- `price` ≤ `mrp`
- `quantity` ≥ 0 (integer)
- `mrp` and `price` must be valid numbers.

Re-uploading a CSV with the same SKU updates the existing record (upsert).

**Request**
```bash
curl -X POST -F "file=@sample_products.csv" http://localhost:8000/upload
```

**Response `200 OK`**
```json
{
  "stored": 20,
  "failed": []
}
```

**Response with invalid rows**
```json
{
  "stored": 19,
  "failed": [
    {
      "row": 5,
      "error": "Row 5: price (799.0) must be ≤ mrp (499.0)",
      "data": { "sku": "BAD-001", "name": "...", ... }
    }
  ]
}
```

---

### GET `/products`

Returns all stored products with pagination.

**Query parameters**

| Parameter | Type    | Default | Description               |
|-----------|---------|---------|---------------------------|
| `page`    | integer | `1`     | Page number (1-based)     |
| `limit`   | integer | `10`    | Results per page (max 100)|

**Request**
```bash
curl "http://localhost:8000/products?page=1&limit=5"
```

**Response `200 OK`**
```json
[
  {
    "sku": "TSHIRT-RED-001",
    "name": "Classic Cotton T-Shirt",
    "brand": "StreamThreads",
    "color": "Red",
    "size": "M",
    "mrp": 799.0,
    "price": 499.0,
    "quantity": 20
  },
  ...
]
```

---

### GET `/products/search`

Search and filter products. All parameters are optional and combinable.

**Query parameters**

| Parameter  | Type  | Description                              |
|------------|-------|------------------------------------------|
| `brand`    | string | Partial, case-insensitive brand match   |
| `color`    | string | Partial, case-insensitive color match   |
| `minPrice` | float  | Minimum price (inclusive)               |
| `maxPrice` | float  | Maximum price (inclusive)               |

**Examples**

```bash
# By brand
curl "http://localhost:8000/products/search?brand=StreamThreads"

# By color
curl "http://localhost:8000/products/search?color=Red"

# By price range
curl "http://localhost:8000/products/search?minPrice=500&maxPrice=2000"

# Combined
curl "http://localhost:8000/products/search?brand=BloomWear&maxPrice=2500"
```

**Response `200 OK`**
```json
[
  {
    "sku": "DRESS-PNK-S",
    "name": "Floral Summer Dress",
    "brand": "BloomWear",
    "color": "Pink",
    "size": "S",
    "mrp": 2499.0,
    "price": 2199.0,
    "quantity": 10
  }
]
```

**Error `400`** — returned when `minPrice > maxPrice`:
```json
{ "detail": "minPrice must be less than or equal to maxPrice" }
```
