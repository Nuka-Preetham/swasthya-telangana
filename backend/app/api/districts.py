from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import District, Hospital
from app.schemas.api import DistrictOut

router = APIRouter(tags=["Districts"])


@router.get("/districts", response_model=List[DistrictOut])
def list_districts(db: Session = Depends(get_db)):
    districts = db.query(District).order_by(District.name.asc()).all()
    counts = dict(
        db.query(Hospital.district_id, func.count(Hospital.id))
        .filter(Hospital.is_demo.is_(False))
        .group_by(Hospital.district_id)
        .all()
    )
    return [
        DistrictOut(
            id=d.id,
            name=d.name,
            code=d.code,
            headquarters=d.headquarters,
            latitude=d.latitude,
            longitude=d.longitude,
            hospital_count=counts.get(d.id, 0),
        )
        for d in districts
    ]
