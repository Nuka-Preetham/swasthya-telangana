from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import UserFeedback
from app.schemas.api import FeedbackCreate, FeedbackOut

router = APIRouter(tags=["Feedback"])


@router.post("/feedback", response_model=FeedbackOut, status_code=status.HTTP_201_CREATED)
def submit_feedback(payload: FeedbackCreate, db: Session = Depends(get_db)):
    item = UserFeedback(
        hospital_id=payload.hospital_id,
        scheme_id=payload.scheme_id,
        feedback_type=payload.feedback_type,
        reporter_name=payload.reporter_name.strip(),
        reporter_email=payload.reporter_email.strip() if payload.reporter_email else None,
        message=payload.message.strip(),
        suggested_correction=payload.suggested_correction,
        status="pending",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return FeedbackOut(
        id=item.id,
        hospital_id=item.hospital_id,
        scheme_id=item.scheme_id,
        feedback_type=item.feedback_type,
        reporter_name=item.reporter_name,
        reporter_email=item.reporter_email,
        message=item.message,
        suggested_correction=item.suggested_correction,
        status=item.status,
        admin_notes=item.admin_notes,
        created_at=item.created_at,
        reviewed_at=item.reviewed_at,
    )
