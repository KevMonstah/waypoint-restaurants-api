from fastapi import APIRouter, Depends, Query
from db.mongo import restaurants_db as db
from auth.dependencies import verify_api_key

# change your db connection to sample_mflix for this
# db = client['sample_mflix']

router = APIRouter(prefix="/api/v1/restaurants", tags=["restaurants"])

@router.get('/borough-restaurants')
async def restaurants_per_borough(api_key: str = Depends(verify_api_key)):

    '''
    boroughPipeline = 
    [
        {
            "$group": {
                "_id": "$borough",
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"count": -1}},
        {"$project": {
            "borough": "$_id",    # rename _id to borough
            "count": 1,
            "_id": 0              # hide _id
        }}
    ]
    '''
    boroughPipeline = [
        {
            "$group": {
                "_id": "$borough",    # group BY borough, not None
                "count": {"$sum": 1}  # count is the field name, not borough
            }
        },
        {"$sort": {"count": -1}},
        {"$project": {
            "borough": "$_id",    # rename _id to borough
            "count": 1,
            "_id": 0              # hide _id
        }}
    ]

    return list(db.restaurants.aggregate(boroughPipeline))


@router.get('/common-cuisine')
async def common_cuisine(api_key: str = Depends(verify_api_key)):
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
        {"$project": {
            "cuisine": "$_id",
            "count": 1,
            "_id": 0
        }},
    ]

    return list(db.restaurants.aggregate(cuisinePipeline))

@router.get('/net-average')
async def net_average(api_key: str = Depends(verify_api_key)):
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
    return result[0] if result else {}


@router.get('/averages')
async def restaurant_average(
    method: str = Query(default="cuisine", description="'cuisine' or 'net'"),
    api_key: str = Depends(verify_api_key)
):
    if method == "net":
        pipeline = [
            {"$match": {"grades": {"$exists": True}}},
            {"$unwind": "$grades"},
            {"$match": {"grades.score": {"$gt": 0}}},
            {"$group": {
                "_id": "$restaurant_id",
                "restaurant_avg": {"$avg": "$grades.score"}
            }},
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
        return result[0] if result else {}

    else:  # default — by cuisine
        pipeline = [
            {"$match": {"grades": {"$exists": True}}},
            {"$unwind": "$grades"},
            {"$match": {"grades.score": {"$gt": 0}}},
            {"$group": {
                "_id": "$cuisine",
                "avg_score": {"$avg": "$grades.score"},
                "inspection_count": {"$sum": 1}
            }},
            {"$match": {"inspection_count": {"$gte": 50}}},
            {"$sort": {"avg_score": 1}},
            {"$limit": 10},
            {"$project": {
                "cuisine": "$_id",
                "avg_score": {"$round": ["$avg_score", 2]},
                "inspection_count": 1,
                "_id": 0
            }}
        ]
        return list(db.restaurants.aggregate(pipeline))
