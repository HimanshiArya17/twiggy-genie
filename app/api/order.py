import math
import json
import uuid
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth_dependency import get_current_user
from app.models.user import User
from app.models.entities import Restaurant, Dish
from app.models.cart import CartItem
from app.models.orders import Order, OrderItem, OrderConfirmation
from app.schemas.order import PlaceOrderRequest

router = APIRouter(prefix="/orders", tags=["Orders"])

DELIVERY_FEE = 40
TAX_RATE = 0.05


def validate_dish_for_user(dish: Dish, user: User):
    diet = (user.diet_preference or "any").lower()

    if diet == "veg" and (dish.veg_type or "").lower() != "veg":
        raise HTTPException(
            status_code=400,
            detail=f"{dish.name} does not match your vegetarian preference"
        )

    if diet == "jain" and (
        (dish.veg_type or "").lower() != "veg"
        or not dish.jain_friendly
    ):
        raise HTTPException(
            status_code=400,
            detail=f"{dish.name} is not Jain-friendly"
        )

    user_allergens = {
        a.strip().lower() for a in (user.allergens or [])
    }
    dish_allergens = {
        a.strip().lower() for a in (dish.allergens or [])
    }

    conflicts = user_allergens.intersection(dish_allergens)

    if conflicts:
        raise HTTPException(
            status_code=400,
            detail={
                "message": f"{dish.name} contains allergens in your profile",
                "conflicting_allergens": sorted(conflicts)
            }
        )


def get_cart_data(db: Session, user: User):
    items = db.query(CartItem).filter(
        CartItem.user_id == user.id
    ).all()

    if not items:
        raise HTTPException(status_code=400, detail="Cart is empty")
    restaurant_ids = {item.restaurant_id for item in items}

    if len(restaurant_ids) > 1:
        raise HTTPException(
            status_code=400,
            detail="Your cart cannot contain items from multiple restaurants"
        )
    cart_data = []
    subtotal = 0

    for item in items:
        dish = db.query(Dish).filter(Dish.id == item.dish_id).first()

        if not dish:
            raise HTTPException(
                status_code=400,
                detail=f"Dish {item.dish_id} no longer exists"
            )

        validate_dish_for_user(dish, user)

        item_total = dish.price * item.quantity
        subtotal += item_total

        cart_data.append({
            "dish_id": dish.id,
            "quantity": item.quantity,
            "price": dish.price
        })

    cart_data.sort(key=lambda x: x["dish_id"])

    return items, cart_data, subtotal


def get_restaurant(db: Session, restaurant_id: str):
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if not restaurant or not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is closed or unavailable"
        )

    return restaurant

def validate_restaurant_city(restaurant: Restaurant, user: User):
    restaurant_city = (restaurant.city or "").strip().lower()
    user_city = (user.city or "").strip().lower()

    if not user_city or restaurant_city != user_city:
        raise HTTPException(
            status_code=400,
            detail="This restaurant is outside your delivery city"
        )
def calculate_total(subtotal: int):
    delivery_fee = DELIVERY_FEE
    tax = round(subtotal * TAX_RATE)
    total = subtotal + delivery_fee + tax

    return delivery_fee, tax, total


def check_budget(user: User, total: int):
    if user.budget is not None and total > user.budget:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Order exceeds your profile budget",
                "budget": user.budget,
                "order_total": total
            }
        )

def calculate_distance_km(lat1, lon1, lat2, lon2):
    """Calculate straight-line distance using Haversine formula."""

    earth_radius = 6371

    lat1, lon1, lat2, lon2 = map(
        math.radians,
        [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius * c


def calculate_delivery_eta(db, items, restaurant, user):
    """Estimate preparation and delivery time."""

    prep_times = []

    for item in items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if dish and dish.prep_minutes is not None:
            prep_times.append(dish.prep_minutes)

    prep_minutes = max(prep_times) if prep_times else None

    coordinates_available = all([
        restaurant.lat is not None,
        restaurant.lng is not None,
        user.latitude is not None,
        user.longitude is not None
    ])

    if not coordinates_available:
        return {
            "estimated_prep_minutes": prep_minutes,
            "estimated_travel_minutes": None,
            "estimated_delivery_minutes": None,
            "eta_note": "Delivery coordinates unavailable. Update your profile to calculate ETA."
        }

    distance = calculate_distance_km(
        restaurant.lat,
        restaurant.lng,
        user.latitude,
        user.longitude
    )

    # Approximate road distance
    road_distance = distance * 1.3

    # Assumed average delivery speed
    average_speed = 20

    travel_minutes = math.ceil(
        (road_distance / average_speed) * 60
    )

    total_minutes = (
        prep_minutes + travel_minutes
        if prep_minutes is not None
        else None
    )

    return {
        "estimated_distance_km": round(road_distance, 2),
        "estimated_prep_minutes": prep_minutes,
        "estimated_travel_minutes": travel_minutes,
        "estimated_delivery_minutes": total_minutes,
        "eta_note": "Estimated using preparation time and assumed average delivery speed; actual time may vary."
    }

@router.post("/preview")
def preview_order(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    items, cart_data, subtotal = get_cart_data(db, current_user)
    restaurant = get_restaurant(db, items[0].restaurant_id)
    validate_restaurant_city(restaurant, current_user)
    eta = calculate_delivery_eta(
        db,
        items,
        restaurant,
        current_user
    )
    delivery_fee, tax, total = calculate_total(subtotal)
    check_budget(current_user, total)

    confirmation_id = str(uuid.uuid4())
    snapshot = json.dumps(cart_data, sort_keys=True)

    confirmation = OrderConfirmation(
        confirmation_id=confirmation_id,
        user_id=current_user.id,
        cart_snapshot=snapshot,
        expires_at=datetime.utcnow() + timedelta(minutes=5),
        used=0
    )

    db.add(confirmation)
    db.commit()

    return {
        "message": "Order preview generated. Confirmation required.",
        "confirmation_id": confirmation_id,
        "expires_in_minutes": 5,
        "restaurant": restaurant.name,
        "items": cart_data,
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "tax": tax,
        "total": total,
        "requires_confirmation": True,
        **eta,
    }


@router.post("/place")
def place_order(
    request: PlaceOrderRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    confirmation = db.query(OrderConfirmation).filter(
        OrderConfirmation.confirmation_id == request.confirmation_id
    ).first()

    if not confirmation:
        raise HTTPException(
            status_code=404,
            detail="Invalid confirmation ID"
        )

    if confirmation.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Confirmation does not belong to this user"
        )

    if confirmation.used:
        raise HTTPException(
            status_code=400,
            detail="Confirmation has already been used"
        )

    if datetime.utcnow() > confirmation.expires_at:
        raise HTTPException(
            status_code=400,
            detail="Confirmation expired. Preview your order again."
        )

    items, cart_data, subtotal = get_cart_data(db, current_user)

    current_snapshot = json.dumps(cart_data, sort_keys=True)

    if current_snapshot != confirmation.cart_snapshot:
        confirmation.used = 1
        db.commit()

        raise HTTPException(
            status_code=400,
            detail="Cart has changed. Please preview your order again."
        )

    restaurant = get_restaurant(db, items[0].restaurant_id)
    validate_restaurant_city(restaurant, current_user)
    delivery_fee, tax, total = calculate_total(subtotal)
    check_budget(current_user, total)

    order_id = str(uuid.uuid4())

    order = Order(
        id=order_id,
        user_id=current_user.id,
        restaurant_id=restaurant.id,
        confirmation_id=confirmation.confirmation_id,
        status="PLACED",
        subtotal=subtotal,
        delivery_fee=delivery_fee,
        tax=tax,
        total=total,
        created_at=datetime.utcnow()
    )

    db.add(order)

    for item in items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        db.add(OrderItem(
            order_id=order_id,
            dish_id=dish.id,
            dish_name=dish.name,
            price=dish.price,
            quantity=item.quantity
        ))

    confirmation.used = 1

    for item in items:
        db.delete(item)

    db.commit()

    return {
        "message": "Order placed successfully",
        "order_id": order_id,
        "status": order.status,
        "restaurant": restaurant.name,
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "tax": tax,
        "total": total
    }
