from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import Restaurant, Dish

router = APIRouter(prefix="/restaurants", tags=["Restaurants"])


@router.get("/")
def search_restaurants(
    city: str | None = None,
    cuisine: str | None = None,
    veg_only: bool = False,
    jain_only: bool = False,
    max_price: int | None = Query(default=None, ge=1),
    min_rating: float | None = Query(default=None, ge=0, le=5),
    spice_level: int | None = Query(default=None, ge=1, le=5),
    db: Session = Depends(get_db)
):

    query = db.query(Restaurant, Dish).join(
        Dish, Restaurant.id == Dish.restaurant_id
    )

    # Never return closed restaurants for ordering
    query = query.filter(Restaurant.is_open == True)

    if city:
        query = query.filter(Restaurant.city.ilike(city))

    if cuisine:
        query = query.filter(Restaurant.cuisine.ilike(f"%{cuisine}%"))

    if min_rating is not None:
        query = query.filter(Restaurant.rating >= min_rating)

    if veg_only:
        query = query.filter(Dish.veg_type == "veg")

    if jain_only:
        query = query.filter(Dish.jain_friendly == True)

    if max_price is not None:
        query = query.filter(Dish.price <= max_price)

    if spice_level is not None:
        query = query.filter(Dish.spice_level == spice_level)

    rows = query.all()

    results = {}

    for restaurant, dish in rows:

        if restaurant.id not in results:
            results[restaurant.id] = {
                "id": restaurant.id,
                "name": restaurant.name,
                "city": restaurant.city,
                "cuisine": restaurant.cuisine,
                "rating": restaurant.rating,
                "dishes": []
            }

        results[restaurant.id]["dishes"].append({
            "id": dish.id,
            "name": dish.name,
            "price": dish.price,
            "veg_type": dish.veg_type,
            "jain_friendly": dish.jain_friendly,
            "spice_level": dish.spice_level,
            "allergens": dish.allergens,
            "prep_minutes": dish.prep_minutes
        })

    return {
        "count": len(results),
        "restaurants": list(results.values())
    }