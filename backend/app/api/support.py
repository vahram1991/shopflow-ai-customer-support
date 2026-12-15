
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.dependencies import require_support_agent
from app.models.customer import Customer
from app.services.support_service import get_support_tickets


router = APIRouter(
    prefix="/api/support",
    tags=["Support"],
)


@router.get("/tickets")
def read_support_tickets(
    db: Session = Depends(get_db),
    support_agent: Customer = Depends(require_support_agent),
):
    return get_support_tickets(db=db)
