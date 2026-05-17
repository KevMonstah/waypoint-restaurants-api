from pymongo import MongoClient
from dotenv import load_dotenv
from pprint import pprint
import os

load_dotenv()
client = MongoClient(os.getenv("MONGO_URI"))

databaseNames = client.list_database_names()
print(f"Database Names {databaseNames}")

'''
for dName in databaseNames:
    db = client[dName]
    print(db)
    pprint(db.list_collection_names())
    collectionNames = db.list_collection_names()
    print()
    for cName in collectionNames:
        collection = db[cName]
        pprint(collection.find_one())
        print()
    print()
'''

db = client['sample_mflix']
print(f"sample_mflix db, Collection: {db.list_collection_names()}")

pprint(f"Found movie: {db.movies.find_one()}")
print()

# 1. count total movies
print(f"1.  Total movies: {db.movies.count_documents({})}")
print()

print("2.  Highest Rated\n")

# 2. highest rated movies on IMDB (min 1000 votes)
top_rated = list(db.movies.find(
    {"imdb.rating": {"$gte": 8.5}, "imdb.votes": {"$gte": 1000}},
    {"title": 1, "imdb.rating": 1, "year": 1, "_id": 0}
).sort("imdb.rating", -1).limit(10))

for m in top_rated:
    print(f"{m['title']} ({m['year']}) — {m['imdb']['rating']}")

print("\n3.  By count\n")
# 3. movies by genre count
pipeline = [
    {"$unwind": "$genres"},
    {"$group": {"_id": "$genres", "count": {"$sum": 1}}},
    {"$sort": {"count": -1}},
    {"$limit": 10}
]
for r in db.movies.aggregate(pipeline):
    print(f"{r['_id']}: {r['count']}")

print("\n4.  By average IMDB rating\n")
# 4. average IMDB rating by decade
pipeline = [
    {"$match": {"imdb.rating": {"$gt": 0}, "year": {"$type": "int"}}},
    {"$group": {
        "_id": {"$subtract": ["$year", {"$mod": ["$year", 10]}]},  # round to decade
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
for r in db.movies.aggregate(pipeline):
    print(f"{r['decade']}s: avg={r['avg_rating']} count={r['movie_count']}")

print("\n5.  By director with most movies\n")
# 5. directors with most movies, min 5 films
pipeline = [
    {"$unwind": "$directors"},
    {"$group": {
        "_id": "$directors",
        "movie_count": {"$sum": 1},
        "avg_rating": {"$avg": "$imdb.rating"}
    }},
    {"$match": {"movie_count": {"$gte": 5}}},
    {"$sort": {"movie_count": -1}},
    {"$limit": 10},
    {"$project": {
        "director": "$_id",
        "movie_count": 1,
        "avg_rating": {"$round": ["$avg_rating", 2]},
        "_id": 0
    }}
]
for r in db.movies.aggregate(pipeline):
    print(f"{r['director']}: {r['movie_count']} films, avg rating {r['avg_rating']}")

print("\n6.  genre combinations that score highest on IMDB\n")
# 6. genre combinations that score highest on IMDB
# movies with exactly 2 genres, find best performing pairs
pipeline = [
    {"$match": {
        "imdb.rating": {"$gt": 0},
        "imdb.votes": {"$gte": 500},
        "genres": {"$exists": True, "$type": "array"},  # must exist and be array
        "$expr": {"$eq": [{"$size": "$genres"}, 2]}  # exactly 2 genres
    }},
    {"$group": {
        "_id": "$genres",
        "avg_rating": {"$avg": "$imdb.rating"},
        "count": {"$sum": 1}
    }},
    {"$match": {"count": {"$gte": 10}}},  # min 10 movies
    {"$sort": {"avg_rating": -1}},
    {"$limit": 10},
    {"$project": {
        "genres": "$_id",
        "avg_rating": {"$round": ["$avg_rating", 2]},
        "count": 1,
        "_id": 0
    }}
]
for r in db.movies.aggregate(pipeline):
    print(f"{r['genres']}: avg={r['avg_rating']} ({r['count']} films)")

print("\n7.  cast members appearing in most movies\n")
# 7. cast members appearing in most movies
pipeline = [
    {"$unwind": "$cast"},
    {"$group": {
        "_id": "$cast",
        "movie_count": {"$sum": 1},
        "avg_rating": {"$avg": "$imdb.rating"},
        "genres": {"$addToSet": "$genres"}
    }},
    {"$match": {"movie_count": {"$gte": 20}}},
    {"$sort": {"movie_count": -1}},
    {"$limit": 10},
    {"$project": {
        "actor": "$_id",
        "movie_count": 1,
        "avg_rating": {"$round": ["$avg_rating", 2]},
        "_id": 0
    }}
]
for r in db.movies.aggregate(pipeline):
    print(f"{r['actor']}: {r['movie_count']} movies, avg rating {r['avg_rating']}")

db = client['sample_restaurants']
print(f"\n\nsample_restaurants Collections: {db.list_collection_names()}\n")
pprint(db.restaurants.find_one())
print(f"\n1.  Total restaurants: {db.restaurants.count_documents({})}\n")

print(f"2.  restaurants per borough: \n")

boroughPipeline = [
    {
        "$group": {
            "_id": "$borough",    # group BY borough, not None
            "count": {"$sum": 1}  # count is the field name, not borough
        }
    },
    {
        "$sort": {"count": -1}
    }
]

for r in db.restaurants.aggregate(boroughPipeline):
    print(f"{r['_id']}: {r['count']}")

print()

print(f"3.  Most common cuisines: \n")

cuisinePipeline = [
    {
        "$group": {
            "_id": "$cuisine",    # group BY borough, not None
            "count": {"$sum": 1}  # count is the field name, not borough
        }
    },
    {
        "$sort": {"count": -1},
    },
    {
        "$limit": 10,
    },
]

for r in db.restaurants.aggregate(cuisinePipeline):
    print(f"{r['_id']}: {r['count']}")

print()

print(f"4.  Restaurants that have ever gotten a C grade: \n")

'''
    "grades": {"$elemMatch": {
        "grade": "C",
    }}

        "$match": {
            "grades": {
                "$elemMatch": {
                    "score": {"$gt": 80},
                    "type": "exam"
                }
            }
        }
'''
'''
inspectionPipeline = [
    {
        "$match": {
            "grades": {
                "$exists": True,
                "$elemMatch": {
                    "grade": "C",
                }
            },
        }
    },
    {"$project": {
        "name": 1,
        "borough": 1,
        "grades": 1,
    }},
    #{"$sort": {"inspection_count": -1}},
    {"$limit": 50}
]

#for r in db.restaurants.aggregate(inspectionPipeline):
#    #print(f"{r['_id']}: {r['name']} {r['borough']} \tInspections:{r['inspection_count']}")
#    print(f"{r['_id']}: {r['name']} {r['borough']}")

for r in db.restaurants.aggregate(inspectionPipeline):
    c_grades = [g for g in r['grades'] if g['grade'] == 'C']
    dates = [g['date'].strftime('%Y-%m-%d') for g in c_grades]
    print(f"{r['name']} {r['borough']} — C on: {', '.join(dates)}")

print(db.restaurants.count_documents({
    "grades": {"$elemMatch": {"grade": "C"}}
}))
'''

inspectionPipeline = [
    {
        "$match": {
            "grades": {
                "$exists": True,
                "$elemMatch": {"grade": "C"}
            }
        }
    },
    {"$project": {
        "name": 1,
        "borough": 1,
        "grades": 1,
        "c_count": {
            "$size": {
                "$filter": {
                    "input": "$grades",
                    "as": "g",
                    "cond": {"$eq": ["$$g.grade", "C"]}
                }
            }
        }
    }},
    {"$sort": {"c_count": -1}},
    {"$limit": 10}
]

for r in db.restaurants.aggregate(inspectionPipeline):
    print(f"{r['name']} {r['borough']} — C grades: {r['c_count']}")

print()


print(f"5.  Average score by cuisine — use $unwind on grades: \n")

'''
inspectionPipeline = [
    {"$match": {"grades": {"$exists": True}}},
    { "$unwind": "$grades" },
    {"$project": 
        {
            "name": 1,
            "borough": 1,
            "grades": 1,
            "c_count": {
                "$group": {
                    "_id": None,
                    "average_grade": {
                        "$avg": "$grades.score"
                    }
                }
            },
        },
    },
    {"$sort": {"c_count": -1}},
    {"$limit": 10}
]

for r in db.restaurants.aggregate(inspectionPipeline):
    print(f"{r['_id']}: {r['name']} {r['borough']} \t grades:{r['c_count']}")
'''

cuisineScorePipeline = [
    {"$match": {"grades": {"$exists": True}}},
    {"$unwind": "$grades"},              # one doc per inspection
    {"$match": {"grades.score": {"$gt": 0}}},  # exclude zero/missing scores
    {"$group": {
        "_id": "$cuisine",              # group by cuisine
        "avg_score": {"$avg": "$grades.score"},  # avg all scores
        "inspection_count": {"$sum": 1}
    }},
    {"$match": {"inspection_count": {"$gte": 50}}},  # min 50 inspections
    {"$sort": {"avg_score": 1}},        # lower score = better in NYC
    {"$limit": 10},
    {"$project": {
        "cuisine": "$_id",
        "avg_score": {"$round": ["$avg_score", 2]},
        "inspection_count": 1,
        "_id": 0
    }}
]

for r in db.restaurants.aggregate(cuisineScorePipeline):
    print(f"{r['cuisine']}: avg score={r['avg_score']} ({r['inspection_count']} inspections)")

print()

pipeline = [
    {"$match": {"grades": {"$exists": True}}},
    {"$unwind": "$grades"},
    {"$match": {"grades.score": {"$gt": 0}}},
    {"$group": {
        "_id": None,                              # all documents
        "avg_score": {"$avg": "$grades.score"},
        "total_inspections": {"$sum": 1}
    }},
    {"$project": {
        "_id": 0,
        "avg_score": {"$round": ["$avg_score", 2]},
        "total_inspections": 1
    }}
]

result = list(db.restaurants.aggregate(pipeline))
print(result[0])

print()

pipeline = [
    {"$match": {"grades": {"$exists": True}}},
    {"$unwind": "$grades"},
    {"$match": {"grades.score": {"$gt": 0}}},
    
    # first group — average score per restaurant
    {"$group": {
        "_id": "$restaurant_id",
        "restaurant_avg": {"$avg": "$grades.score"}
    }},
    
    # second group — average of all those averages
    {"$group": {
        "_id": None,
        "avg_of_avgs": {"$avg": "$restaurant_avg"},
        "restaurant_count": {"$sum": 1}
    }},
    
    {"$project": {
        "_id": 0,
        "avg_of_avgs": {"$round": ["$avg_of_avgs", 2]},
        "restaurant_count": 1
    }}
]

result = list(db.restaurants.aggregate(pipeline))
print(result[0])

print()

print(f"6.  Most inspections: \n")

inspectionPipeline = [
    {"$match": {"grades": {"$exists": True}}},
    {"$project": {
        "name": 1,
        "borough": 1,
        "inspection_count": {"$size": "$grades"}
    }},
    {"$sort": {"inspection_count": -1}},
    {"$limit": 10}
]

for r in db.restaurants.aggregate(inspectionPipeline):
    print(f"{r['_id']}: {r['name']} {r['borough']} \tInspections:{r['inspection_count']}")

print()


'''
_id, restaurant_id, name, borough, cuisine,
address (building, coord, street, zipcode),
grades (array of: date, grade, score)

Count restaurants by borough
Most common cuisines
Restaurants that have ever gotten a C grade
Average score by cuisine — use $unwind on grades
Restaurants with the most inspections

sample_restaurants Collections: ['restaurants', 'neighborhoods']
{'_id': ObjectId('5eb3d668b31de5d588f4292a'),
 'address': {'building': '2780',
             'coord': [-73.98241999999999, 40.579505],
             'street': 'Stillwell Avenue',
             'zipcode': '11224'},
 'borough': 'Brooklyn',
 'cuisine': 'American',
 'grades': [{'date': datetime.datetime(2014, 6, 10, 0, 0),
             'grade': 'A',
             'score': 5},
            {'date': datetime.datetime(2013, 6, 5, 0, 0),
             'grade': 'A',
             'score': 7},
            {'date': datetime.datetime(2012, 4, 13, 0, 0),
             'grade': 'A',
             'score': 12},
            {'date': datetime.datetime(2011, 10, 12, 0, 0),
             'grade': 'A',
             'score': 12}],
 'name': 'Riviera Caterer',
 'restaurant_id': '40356018'}
1.  Total restaurants: 25359

'''
