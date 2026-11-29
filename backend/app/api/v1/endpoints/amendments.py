from fastapi import APIRouter
from app.schemas.amendments import AmendmentTimelineResponse
from app.services.amendments.engine import get_amendments_timeline

router = APIRouter()

@router.get("/timeline", response_model=AmendmentTimelineResponse)
def get_amendments():
    return get_amendments_timeline()
