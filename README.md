# Waypoint Restaurants API

A production-style REST API built with FastAPI and MongoDB, demonstrating 
async database access, aggregation pipelines, API key authentication, 
and a full pytest test suite.

## Tech Stack
- **FastAPI** — async REST API framework
- **MongoDB / Motor** — async MongoDB driver
- **Pydantic** — request/response validation and serialization
- **pytest** — test suite with fixtures and TestClient
- **Python 3.11**

## Features
- Borough and cuisine aggregation endpoints
- Inspection score analysis and grading
- Top-rated restaurant queries
- API key authentication via request header
- Async MongoDB aggregation pipelines
- Full pytest test coverage with auth header handling

## Project Structure
├── main.py              # FastAPI app, router registration
├── auth/                # API key verification, dependencies
├── db/                  # MongoDB connection and client
├── models/              # Pydantic request/response models
├── routers/             # Route handlers (restaurants, movies)
├── test_restaurants.py  # Restaurant endpoint tests
├── test_movies.py       # Movie endpoint tests
└── .env.example         # Environment variable template

## Environment Variables
Copy `.env.example` to `.env` and fill in your values:
MONGO_URI=your_mongodb_connection_string_here
API_KEY=your_api_key_here

## Running Locally
```bash
# Install dependencies
pip install fastapi motor pydantic pytest httpx python-dotenv uvicorn

# Run the API
uvicorn main:app --reload

# Run tests
pytest -v
```

## API Endpoints
### Restaurants
- `GET /api/v1/restaurants/boroughs` — count by borough
- `GET /api/v1/restaurants/top-cuisines` — most common cuisines
- `GET /api/v1/restaurants/inspection-counts` — inspection frequency
- `GET /api/v1/restaurants/grade-c` — C-grade offenders
- `GET /api/v1/restaurants/avg-scores` — average scores by cuisine

### Authentication
All endpoints require an `X-API-Key` header. Invalid or missing key returns `403 Forbidden`.
