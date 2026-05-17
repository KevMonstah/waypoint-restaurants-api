from fastapi import APIRouter, HTTPException, Depends
from models.ideas import IdeaCreate, IdeaResponse
from db.mongo import ideas_db as db
from auth.dependencies import verify_api_key, verify_token
from bson import ObjectId
from typing import List

router = APIRouter(
    prefix="/api/v1/ideas",
    tags=["ideas"]
)

# --- LIST ALL IDEAS --- protected by API key
@router.get('/', response_model=List[IdeaResponse])
async def list_ideas(api_key: str = Depends(verify_api_key)):
    ideas = list(db.ideas.find())
    for idea in ideas:
        idea['id'] = str(idea.pop('_id'))
    return ideas

# --- GET ONE IDEA --- protected by JWT
@router.get('/{idea_id}', response_model=IdeaResponse)
async def get_idea(idea_id: str, username: str = Depends(verify_token)):
    idea = db.ideas.find_one({"_id": ObjectId(idea_id)})
    if not idea:
        raise HTTPException(status_code=404, detail="Idea not found")
    idea['id'] = str(idea.pop('_id'))
    return idea

# --- CREATE IDEA --- protected by JWT
@router.post('/', response_model=IdeaResponse)
async def create_idea(idea: IdeaCreate, username: str = Depends(verify_token)):
    result = db.ideas.insert_one(idea.model_dump())
    new_idea = db.ideas.find_one({"_id": result.inserted_id})
    new_idea['id'] = str(new_idea.pop('_id'))
    return new_idea

# --- DELETE IDEA --- protected by JWT
@router.delete('/{idea_id}')
async def delete_idea(idea_id: str, username: str = Depends(verify_token)):
    result = db.ideas.delete_one({"_id": ObjectId(idea_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Idea not found")
    return {"deleted": idea_id}
