from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
app = FastAPI(
    title="Twiggy Genie",
    description="AI powered food ordering app",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie ",
    }
@app.get("/health")
def health():
    return {
        "status": "healthy",
    }
from app.api.restaurants import router as restaurant_router
app.include_router(restaurant_router)
from app.api.menu import router as menu_router
app.include_router(menu_router)
from app.models.cart import CartItem
from app.api.cart import router as cart_router
app.include_router(cart_router)
from app.core.database import Base, engine
from app.models.entities import Restaurant, Dish
from app.models.orders import Order, OrderItem, OrderConfirmation
from app.api.order import router as orders_router
app.include_router(orders_router)
from app.api.order_management import router as order_management_router
app.include_router(order_management_router)
from app.models.user import User
from app.api.auth import router as auth_router
app.include_router(auth_router)
from app.api.chat import router as chat_router
app.include_router(chat_router)
Base.metadata.create_all(bind=engine)