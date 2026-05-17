from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
headers = {"X-API-Key": "netapp-secret-key-123"}

def test_top_rated_default():
    response = client.get('/api/v1/movies/top-rated', headers=headers)
    assert response.status_code == 200
    movies = response.json()
    assert len(movies) == 10              # default limit
    assert movies[0]['imdb']['rating'] >= 8.0   # min rating respected

def test_top_rated_custom_params():
    response = client.get(
        '/api/v1/movies/top-rated?min_rating=9.4&limit=5',
        headers=headers
    )
    assert response.status_code == 200
    movies = response.json()
    assert len(movies) <= 5
    for m in movies:
        assert m['imdb']['rating'] >= 9.4

def test_by_decade():
    response = client.get('/api/v1/movies/by-decade', headers=headers)
    assert response.status_code == 200
    decades = response.json()
    assert len(decades) > 0
    assert 'decade' in decades[0]
    assert 'avg_rating' in decades[0]

def test_top_actors_default():
    response = client.get('/api/v1/movies/top-actors', headers=headers)
    assert response.status_code == 200
    actors = response.json()
    assert len(actors) == 10
    assert 'actor' in actors[0]
    assert 'movie_count' in actors[0]

def test_top_actors_high_threshold():
    response = client.get(
        '/api/v1/movies/top-actors?min_movies=50',
        headers=headers
    )
    assert response.status_code == 200
    actors = response.json()
    assert len(actors) == 3    # Depardieu, De Niro, Caine
    for a in actors:
        assert a['movie_count'] >= 50

def test_no_api_key():
    response = client.get('/api/v1/movies/top-rated')
    assert response.status_code == 403
