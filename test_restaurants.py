from fastapi.testclient import TestClient
from main import app
from typing import Literal

client = TestClient(app)
headers = {"X-API-Key": "netapp-secret-key-123"}

def test_top_rated_default():
    response = client.get('/api/v1/restaurants/borough-restaurants', headers=headers)
    assert response.status_code == 200
    boroughs = response.json()
    assert len(boroughs) == 6              # default limit
    #assert boroughs[0]['imdb']['rating'] >= 8.0   # min rating respected

def test_common_cuisine():
    response = client.get(
        '/api/v1/restaurants/common-cuisine',
        headers=headers
    )
    assert response.status_code == 200
    cuisines = response.json()
    assert len(cuisines) == 10        # limit is 10
    assert 'cuisine' in cuisines[0]   # field renamed correctly
    assert 'count' in cuisines[0]
    # American should be #1
    assert cuisines[0]['cuisine'] == 'American'
    #for c in cuisines:
    #    assert c['cuisine']

def test_net_average():
    response = client.get('/api/v1/restaurants/net-average', headers=headers)
    assert response.status_code == 200
    averages = response.json()
    assert averages is not None
    assert 'avg_of_avgs' in averages
    assert 'restaurant_count' in averages
    assert averages['avg_of_avgs'] > 0.0
    assert averages['restaurant_count'] > 20000    # you know there are 24k+ restaurants

#  method: Literal["cuisine", "net"] = Query(default="cuisine")

def test_average_by_cuisine():
    response = client.get(
        '/api/v1/restaurants/averages',
        headers=headers
    )
    assert response.status_code == 200
    cuisines = response.json()
    assert isinstance(cuisines, list)
    assert len(cuisines) == 10
    assert 'cuisine' in cuisines[0]
    assert 'avg_score' in cuisines[0]
    assert cuisines[0]['avg_score'] > 0.0

def test_average_net():
    response = client.get(
        '/api/v1/restaurants/averages?method=net',
        headers=headers
    )
    assert response.status_code == 200
    result = response.json()
    assert isinstance(result, dict)
    assert 'avg_of_avgs' in result
    assert 'restaurant_count' in result
    assert result['avg_of_avgs'] > 0.0
    assert result['restaurant_count'] > 20000

def test_average_invalid_method():
    response = client.get(
        '/api/v1/restaurants/averages?method=invalid',
        headers=headers
    )
    assert response.status_code == 200
    # falls through to cuisine default
    cuisines = response.json()
    assert isinstance(cuisines, list)

'''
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
'''

def test_no_api_key():
    response = client.get('/api/v1/restaurants/borough-restaurants')
    assert response.status_code == 403
