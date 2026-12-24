from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.comment import Comment
from app.models.ticket import Ticket


def create_ticket(
    db: Session,
    title: str,
    description: str,
    user_id: int,
    category: str = "general",
    priority: str = "medium",
    ai_classified: bool = False,
) -> Ticket:
    ticket = Ticket(
        title=title,
        description=description,
        user_id=user_id,
        category=category,
        priority=priority,
        ai_classified=ai_classified,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


def get_ticket_by_id(db: Session, ticket_id: int) -> Ticket | None:
    stmt = (
        select(Ticket)
        .options(selectinload(Ticket.comments))
        .where(Ticket.id == ticket_id)
    )
    return db.scalars(stmt).first()


def list_tickets(
    db: Session,
    user_id: int | None = None,
    status: str | None = None,
    priority: str | None = None,
    category: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[Ticket]:
    stmt = select(Ticket)
    if user_id is not None:
        stmt = stmt.where(Ticket.user_id == user_id)
    if status is not None:
        stmt = stmt.where(Ticket.status == status)
    if priority is not None:
        stmt = stmt.where(Ticket.priority == priority)
    if category is not None:
        stmt = stmt.where(Ticket.category == category)

    stmt = stmt.order_by(Ticket.created_at.desc()).offset(offset).limit(limit)
    return list(db.scalars(stmt).all())


def update_ticket(
    db: Session,
    ticket: Ticket,
    status: str | None = None,
    priority: str | None = None,
) -> Ticket:
    if status is not None:
        ticket.status = status
    if priority is not None:
        ticket.priority = priority
    db.commit()
    db.refresh(ticket)
    return ticket


def create_comment(db: Session, content: str, ticket_id: int, author_id: int) -> Comment:
    comment = Comment(
        content=content,
        ticket_id=ticket_id,
        author_id=author_id,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def _count_by_column(db: Session, column) -> dict[str, int]:
    rows = db.execute(select(column, func.count(Ticket.id)).group_by(column)).all()
    return {value: count for value, count in rows}


def get_ticket_stats(db: Session) -> dict:
    total = db.scalar(select(func.count(Ticket.id))) or 0
    return {
        "total": total,
        "by_status": _count_by_column(db, Ticket.status),
        "by_priority": _count_by_column(db, Ticket.priority),
        "by_category": _count_by_column(db, Ticket.category),
    }