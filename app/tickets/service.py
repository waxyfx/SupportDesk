from sqlalchemy.orm import Session 
from . import crud

def get_ticket_by_id(db: Session , ticket_id: int):
    ticket = crud.get_ticket(db, ticket_id)
    return ticket

def update_ticket(db: Session , ticket_id: int , ticket_data: dict):
    ticket = crud.update_ticket(db , ticket_id , ticket_data["title"] , ticket_data["description"])
    return ticket

def delete_ticket(db: Session , ticket_id: int):
    ticket = crud.delete_ticket(db , ticket_id)
    return ticket

def create_ticket(db: Session , ticket_data: dict):
    new_ticket = crud.create_ticket(db, ticket_data["title"] , ticket_data["description"])
    return new_ticket

def get_all_ticket (db: Session):
    return crud.get_all_tickets(db) 