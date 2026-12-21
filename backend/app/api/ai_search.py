from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.agents.discovery_agent import discovery_agent
from app.database import get_readonly_db
from app.schemas.api import AISearchRequest, AISearchResponse

router = APIRouter(tags=["AI Discovery"])


@router.post("/ai/search", response_model=AISearchResponse)
def ai_hospital_search(
    payload: AISearchRequest,
    db: Session = Depends(get_readonly_db),
):
    """
    Citizen AI discovery endpoint powered by Agent 2 (Healthcare Discovery Agent)
    using a strictly READ-ONLY PostgreSQL session and free-tier Gemini RAG with local fallback.
    """
    return discovery_agent.answer_query(
        db=db,
        query=payload.query,
        language=payload.language,
        limit=payload.limit,
        include_pending=payload.include_pending,
    )
