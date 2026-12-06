from app.database import Base, engine
from app.tickets.models import Ticket
from app.users.models import User

Base.metadata.create_all(bind=engine)