
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth_dependency import get_current_user
from app.models.user import User
from app.models.entities import Restaurant, Dish
from app.models.cart import CartItem
from app.models.orders import OrderConfirmation
from app.schemas.cart import AddToCartRequest, UpdateCartRequest

router = APIRouter(prefix="/cart", tags=["Cart"])


def invalidate_confirmations(db: Session, user_id: str):
    confirmations = db.query(OrderConfirmation).filter(
        OrderConfirmation.user_id == user_id,
        OrderConfirmation.used == 0
    ).all()

    for confirmation in confirmations:
        confirmation.used = 1


def validate_dish_for_user(dish: Dish, user: User):
    diet = (user.diet_preference or "any").lower()

    if diet == "veg" and dish.veg_type.lower() != "veg":
        raise HTTPException(
            status_code=400,
            detail="This dish does not match your vegetarian preference"
        )

    if diet == "jain" and (
        dish.veg_type.lower() != "veg" or not dish.jain_friendly
    ):
        raise HTTPException(
            status_code=400,
            detail="This dish is not Jain-friendly"
        )

    user_allergens = {
        allergen.strip().lower()
        for allergen in (user.allergens or [])
    }

    dish_allergens = {
        allergen.strip().lower()
        for allergen in (dish.allergens or [])
    }

    conflicts = user_allergens.intersection(dish_allergens)

    if conflicts:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Dish contains allergens in your profile",
                "conflicting_allergens": sorted(conflicts)
            }
        )


@router.post("/items")
def add_to_cart(
    request: AddToCartRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    dish = db.query(Dish).filter(
        Dish.id == request.dish_id
    ).first()

    if not dish:
        raise HTTPException(status_code=404, detail="Dish not found")

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == dish.restaurant_id
    ).first()

    if not restaurant or not restaurant.is_open:
        raise HTTPException(status_code=400, detail="Restaurant is closed")
    if restaurant.city.strip().lower() != current_user.city.strip().lower():
        raise HTTPException(
            status_code=400,
            detail="This restaurant is outside your delivery city"
        )
    validate_dish_for_user(dish, current_user)

    existing_items = db.query(CartItem).filter(
        CartItem.user_id == current_user.id
    ).all()

    if existing_items and existing_items[0].restaurant_id != dish.restaurant_id:
        raise HTTPException(
            status_code=400,
            detail="Your cart already contains items from another restaurant"
        )

    item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.dish_id == dish.id
    ).first()

    if item:
        item.quantity += request.quantity
    else:
        item = CartItem(
            user_id=current_user.id,
            restaurant_id=dish.restaurant_id,
            dish_id=dish.id,
            quantity=request.quantity
        )
        db.add(item)

    invalidate_confirmations(db, current_user.id)
    db.commit()

    return {
        "message": "Item added to cart",
        "dish_id": dish.id
    }


@router.get("/")
def view_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    items = db.query(CartItem).filter(
        CartItem.user_id == current_user.id
    ).all()

    result = []
    subtotal = 0

    for item in items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if not dish:
            continue

        item_total = dish.price * item.quantity
        subtotal += item_total

        result.append({
            "dish_id": dish.id,
            "name": dish.name,
            "price": dish.price,
            "quantity": item.quantity,
            "item_total": item_total
        })

    return {
        "items": result,
        "item_count": sum(item.quantity for item in items),
        "subtotal": subtotal
    }


@router.patch("/items/{dish_id}")
def update_cart_item(
    dish_id: str,
    request: UpdateCartRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.dish_id == dish_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")

    dish = db.query(Dish).filter(Dish.id == dish_id).first()

    if not dish:
        raise HTTPException(status_code=404, detail="Dish not found")

    validate_dish_for_user(dish, current_user)

    item.quantity = request.quantity

    invalidate_confirmations(db, current_user.id)
    db.commit()

    return {"message": "Cart quantity updated"}


@router.delete("/items/{dish_id}")
def remove_cart_item(
    dish_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.dish_id == dish_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")

    db.delete(item)

    invalidate_confirmations(db, current_user.id)
    db.commit()

    return {"message": "Item removed from cart"}
