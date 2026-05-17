from fastapi import APIRouter, Depends, Query
from db.mongo import movies_db as db
from auth.dependencies import verify_api_key

# change your db connection to sample_mflix for this
# db = client['sample_mflix']

router = APIRouter(prefix="/api/v1/movies", tags=["movies"])

@router.get('/top-rated')
async def top_rated(
    min_votes: int = Query(default=1000),
    min_rating: float = Query(default=8.0),
    limit: int = Query(default=10),
    api_key: str = Depends(verify_api_key)
):
    movies = list(db.movies.find(
        {
            "imdb.rating": {"$gte": min_rating},
            "imdb.votes": {"$gte": min_votes}
        },
        {"title": 1, "year": 1, "imdb.rating": 1, "_id": 0}
    ).sort("imdb.rating", -1).limit(limit))
    return movies

@router.get('/by-decade')
async def ratings_by_decade(api_key: str = Depends(verify_api_key)):
    pipeline = [
        {"$match": {"imdb.rating": {"$gt": 0}, "year": {"$type": "int"}}},
        {"$group": {
            "_id": {"$subtract": ["$year", {"$mod": ["$year", 10]}]},
            "avg_rating": {"$avg": "$imdb.rating"},
            "movie_count": {"$sum": 1}
        }},
        {"$sort": {"_id": 1}},
        {"$project": {
            "decade": "$_id",
            "avg_rating": {"$round": ["$avg_rating", 2]},
            "movie_count": 1,
            "_id": 0
        }}
    ]
    return list(db.movies.aggregate(pipeline))

@router.get('/top-actors')
async def top_actors(
    min_movies: int = Query(default=20),
    limit: int = Query(default=10),
    api_key: str = Depends(verify_api_key)
):
    pipeline = [
        {"$unwind": "$cast"},
        {"$group": {
            "_id": "$cast",
            "movie_count": {"$sum": 1},
            "avg_rating": {"$avg": "$imdb.rating"}
        }},
        {"$match": {"movie_count": {"$gte": min_movies}}},
        {"$sort": {"movie_count": -1}},
        {"$limit": limit},
        {"$project": {
            "actor": "$_id",
            "movie_count": 1,
            "avg_rating": {"$round": ["$avg_rating", 2]},
            "_id": 0
        }}
    ]
    return list(db.movies.aggregate(pipeline))
