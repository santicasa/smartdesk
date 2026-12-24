from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_agent
from app.db.session import get_db
from app.models.user import User
from app.repositories import ticket_repo
from app.schemas.comment import CommentCreate, CommentResponse
from app.schemas.ticket import (
    TicketCategory,
    TicketCreate,
    TicketDetailResponse,
    TicketPriority,
    TicketResponse,
    TicketStatsResponse,
    TicketStatus,
    TicketUpdate,
)
from app.services import ticket_service

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
def create_ticket(
    payload: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ticket_service.create_ticket(db, payload, current_user)


@router.get("", response_model=list[TicketResponse])
def list_tickets(
    status_filter: TicketStatus | None = Query(default=None, alias="status"),
    priority: TicketPriority | None = None,
    category: TicketCategory | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ticket_service.list_tickets_for_user(
        db=db,
        current_user=current_user,
        status_filter=status_filter,
        priority=priority,
        category=category,
        limit=limit,
        offset=offset,
    )


@router.get("/stats", response_model=TicketStatsResponse)
def get_stats(
    db: Session = Depends(get_db),
    _agent: User = Depends(require_agent),
):
    return ticket_repo.get_ticket_stats(db)


@router.get("/{ticket_id}", response_model=TicketDetailResponse)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return ticket_service.get_ticket_for_user(db, ticket_id, current_user)


@router.patch("/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
    _agent: User = Depends(require_agent),
):
    updated_ticket = ticket_service.update_ticket_as_agent(db, ticket_id, payload)
    return updated_ticket


@router.post(
    "/{ticket_id}/comments",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_comment(
    ticket_id: int,
    payload: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    comment = ticket_service.add_comment(db, ticket_id, payload, current_user)
    return comment