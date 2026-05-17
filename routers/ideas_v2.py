# routers/ideas_v2.py
from fastapi import APIRouter, Depends
from db.mongo import ideas_db as db
from auth.dependencies import verify_api_key
from bson import ObjectId

router = APIRouter(
    prefix="/api/v2/ideas",
    tags=["ideas-v2"]
)

# v2 returns additional metadata
@router.get('/')
async def list_ideas(api_key: str = Depends(verify_api_key)):
    ideas = list(db.ideas.find())
    converted = [] 
    #print(f"ideas before conversion: {type(ideas[0]['_id'])}")  # add this

    for i, idea in enumerate(ideas):
        idea['id'] = str(idea['_id'])
        del idea['_id']
        if 'user' in idea:
            idea['user'] = str(idea['user'])    # convert user ObjectId too
        converted.append(idea)
    #print(f"ideas after conversion: {ideas[0]}")  # and this
    #print(f"full converted: {converted}")
    return {
        "count": len(converted),
        "version": "v2",
        "ideas": converted
    }

