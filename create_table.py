from app.database import Base, engine
from app.tickets.models import Ticket

Base.metadata.create_all(bind=engine)