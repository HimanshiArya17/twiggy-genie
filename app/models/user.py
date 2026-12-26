
from sqlalchemy import Column, String, Integer, JSON, Float
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

    full_name = Column(String, nullable=False)
    phone = Column(String, nullable=True)

    address = Column(String, nullable=True)
    city = Column(String, nullable=True)

    # Delivery location coordinates
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    diet_preference = Column(String, default="any")
    allergens = Column(JSON, default=list)

    budget = Column(Integer, nullable=True)
