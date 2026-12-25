from sqlalchemy.orm import Session

from . import crud


def get_ticket_by_id(db: Session, ticket_id: int):
    return crud.get_ticket(db, ticket_id)


def get_all_tickets(db: Session, **filters):
    return crud.get_all_tickets(db, **filters)


def create_ticket(db: Session, ticket_data: dict):
    return crud.create_ticket(
        db, ticket_data["title"], ticket_data["description"], ticket_data["owner_id"]
    )


def update_ticket(db: Session, ticket_id: int, ticket_data: dict):
    return crud.update_ticket(db, ticket_id, {k: v for k, v in ticket_data.items() if v is not None})


def update_ticket_status(db: Session, ticket_id: int, status: str):
    return crud.update_ticket_status(db, ticket_id, status)


def delete_ticket(db: Session, ticket_id: int):
    return crud.delete_ticket(db, ticket_id)

# Original version (disabled)
# from sqlalchemy.orm import Session
#
# from . import crud
#
#
# def get_ticket_by_id(db: Session, ticket_id: int):
#     return crud.get_ticket(db, ticket_id)
#
#
# def get_all_tickets(db: Session):
#     return crud.get_all_tickets(db)
#
#
# def create_ticket(db: Session, ticket_data: dict):
#     return crud.create_ticket(db, ticket_data["title"], ticket_data["description"])
#
#
# def update_ticket(db: Session, ticket_id: int, ticket_data: dict):
#     return crud.update_ticket(
#         db, ticket_id, ticket_data["title"], ticket_data["description"]
#     )
#
#
# def update_ticket_status(db: Session, ticket_id: int, status: str):
#     return crud.update_ticket_status(db, ticket_id, status)
#
#
# def delete_ticket(db: Session, ticket_id: int):
#     return crud.delete_ticket(db, ticket_id)
