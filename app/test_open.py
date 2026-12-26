from sqlalchemy import true

from app.core.database import SessionLocal
from app.models.entities import Restaurant

db = SessionLocal()

restaurant = db.query(Restaurant).filter(
    Restaurant.id == "R009"
).first()

if restaurant:
    restaurant.is_open = True
    db.commit()
    print("R009 reopened")

db.close()