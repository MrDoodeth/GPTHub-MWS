from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.dependencies import get_current_user
from app.models.user import User
from app.services.search_service import SearchService

router = APIRouter()


class SearchRequest(BaseModel):
    query: str
    max_results: int = 5


class SearchResult(BaseModel):
    title: str
    url: str
    snippet: str


@router.post("/", response_model=list[SearchResult])
async def search(body: SearchRequest, user: User = Depends(get_current_user)):
    svc = SearchService()
    results = await svc.search(query=body.query, max_results=body.max_results)
    return [SearchResult(**r) for r in results]
