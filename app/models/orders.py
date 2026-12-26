from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Text
from app.core.database import Base


class OrderConfirmation(Base):
    __tablename__ = "order_confirmations"

    confirmation_id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    cart_snapshot = Column(Text, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    used = Column(Integer, default=0, nullable=False)


class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    restaurant_id = Column(String, ForeignKey("restaurants.id"), nullable=False)
    confirmation_id = Column(
        String,
        ForeignKey("order_confirmations.confirmation_id"),
        unique=True,
        nullable=False
    )
    status = Column(String, default="PLACED")
    subtotal = Column(Integer, nullable=False)
    delivery_fee = Column(Integer, nullable=False)
    tax = Column(Integer, nullable=False)
    total = Column(Integer, nullable=False)
    created_at = Column(DateTime, nullable=False)


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String, ForeignKey("orders.id"), nullable=False)
    dish_id = Column(String, nullable=False)
    dish_name = Column(String, nullable=False)
    price = Column(Integer, nullable=False)
    quantity = Column(Integer, nullable=False)