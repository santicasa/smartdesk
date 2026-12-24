from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.comment import Comment
from app.models.ticket import Ticket
from app.models.user import User
from app.repositories import ticket_repo
from app.schemas.comment import CommentCreate
from app.schemas.ticket import TicketCreate, TicketUpdate


def create_ticket(db: Session, payload: TicketCreate, current_user: User) -> Ticket:
    # En la Etapa 5 acá vamos a llamar a la IA antes de guardar
    return ticket_repo.create_ticket(
        db=db,
        title=payload.title,
        description=payload.description,
        user_id=current_user.id,
    )


def list_tickets_for_user(
    db: Session,
    current_user: User,
    status_filter: str | None = None,
    priority: str | None = None,
    category: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[Ticket]:
    owner_filter = None if current_user.role == "agent" else current_user.id
    return ticket_repo.list_tickets(
        db=db,
        user_id=owner_filter,
        status=status_filter,
        priority=priority,
        category=category,
        limit=limit,
        offset=offset,
    )


def get_ticket_for_user(db: Session, ticket_id: int, current_user: User) -> Ticket:
    ticket = ticket_repo.get_ticket_by_id(db, ticket_id)
    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )
    if current_user.role != "agent" and ticket.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed to access this ticket"
        )
    return ticket


def update_ticket_as_agent(db: Session, ticket_id: int, payload: TicketUpdate) -> Ticket:
    ticket = ticket_repo.get_ticket_by_id(db, ticket_id)
    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )
    return ticket_repo.update_ticket(
        db=db,
        ticket=ticket,
        status=payload.status,
        priority=payload.priority,
    )


def add_comment(
    db: Session,
    ticket_id: int,
    payload: CommentCreate,
    current_user: User,
) -> Comment: 
    get_ticket_for_user(db, ticket_id, current_user)
    return ticket_repo.create_comment(
        db=db,
        content=payload.content,
        ticket_id=ticket_id,
        author_id=current_user.id,
    )