import json

from app.core.database import Base, engine, SessionLocal
from app.models.entities import Restaurant, Dish


def load_json(filename):
    with open(filename, "r", encoding="utf-8") as file:
        return json.load(file)


def seed_database():

    Base.metadata.create_all(bind=engine)

    restaurants = load_json(
        "dataset/twiggy_genie_v1/restaurants.json"
    )

    dishes = load_json(
        "dataset/twiggy_genie_v1/dishes.json"
    )

    db = SessionLocal()

    try:
        for item in restaurants:
            db.merge(Restaurant(**item))

        db.commit()

        for item in dishes:
            db.merge(Dish(**item))

        db.commit()

        print("Dataset loaded successfully!")

        print("Restaurants:", db.query(Restaurant).count())
        print("Dishes:", db.query(Dish).count())

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
