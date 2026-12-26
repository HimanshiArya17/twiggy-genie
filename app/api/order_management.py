
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth_dependency import get_current_user
from app.models.user import User
from app.models.orders import Order, OrderItem
from app.models.entities import Restaurant
from app.api.order import calculate_delivery_eta

router = APIRouter(prefix="/orders", tags=["Order Management"])


@router.get("/{order_id}")
def track_order(
    order_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    items = db.query(OrderItem).filter(
        OrderItem.order_id == order.id
    ).all()

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == order.restaurant_id
    ).first()

    # Calculate ETA using restaurant and user delivery coordinates
    if restaurant:
        eta = calculate_delivery_eta(
            db, items, restaurant, current_user
        )
    else:
        eta = {
            "estimated_distance_km": None,
            "estimated_prep_minutes": None,
            "estimated_travel_minutes": None,
            "estimated_delivery_minutes": None,
            "eta_note": "Restaurant information unavailable."
        }

    return {
        "order_id": order.id,
        "restaurant_id": order.restaurant_id,
        "status": order.status,
        "items": [
            {
                "dish_id": item.dish_id,
                "dish_name": item.dish_name,
                "price": item.price,
                "quantity": item.quantity
            }
            for item in items
        ],
        "subtotal": order.subtotal,
        "delivery_fee": order.delivery_fee,
        "tax": order.tax,
        "total": order.total,
        "created_at": order.created_at,
        **eta
    }


@router.patch("/{order_id}/cancel")
def cancel_order(
    order_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status not in ["PLACED", "ACCEPTED"]:
        raise HTTPException(
            status_code=400,
            detail=f"Order cannot be cancelled in {order.status} status"
        )

    order.status = "CANCELLED"
    db.commit()

    return {
        "message": "Order cancelled successfully",
        "order_id": order.id,
        "status": order.status
    }
