
from fastapi import APIRouter, Query

from app.services.knowledge_service import search_knowledge_base


router = APIRouter(
    prefix="/api/knowledge",
    tags=["Knowledge Base"],
)


@router.get("/search")
def search_knowledge(
    q: str = Query(
        min_length=2,
        max_length=500,
    ),
):
    results = search_knowledge_base(query=q)

    return {
        "query": q,
        "results": results,
        "count": len(results),
    }
