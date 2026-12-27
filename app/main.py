import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine

from app.models.cart import CartItem
from app.models.entities import Restaurant, Dish
from app.models.orders import Order, OrderItem, OrderConfirmation
from app.models.user import User

from app.api.restaurants import router as restaurant_router
from app.api.menu import router as menu_router
from app.api.cart import router as cart_router
from app.api.order import router as orders_router
from app.api.order_management import router as order_management_router
from app.api.auth import router as auth_router
from app.api.chat import router as chat_router


# -------------------------------
# INITIALIZE FASTAPI
# -------------------------------

app = FastAPI(
    title="Twiggy Genie",
    description="AI powered food ordering app",
    version="0.1.0",
)


# -------------------------------
# CORS CONFIGURATION
# -------------------------------

allowed_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in allowed_origins
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------------
# ROOT AND HEALTH ENDPOINTS
# -------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# -------------------------------
# REGISTER API ROUTERS
# -------------------------------

app.include_router(restaurant_router)
app.include_router(menu_router)
app.include_router(cart_router)
app.include_router(orders_router)
app.include_router(order_management_router)
app.include_router(auth_router)
app.include_router(chat_router)


# -------------------------------
# INITIALIZE DATABASE TABLES
# -------------------------------

Base.metadata.create_all(bind=engine)
