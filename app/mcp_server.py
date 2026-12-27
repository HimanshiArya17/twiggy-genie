import os
import json
import httpx

from pathlib import Path
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP


# -------------------------------
# ENVIRONMENT CONFIGURATION
# -------------------------------

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)

API_URL = os.getenv(
    "TWIGGY_API_URL",
    "http://127.0.0.1:8000"
)

ACCESS_TOKEN = os.getenv("TWIGGY_ACCESS_TOKEN")

PORT = int(os.getenv("PORT", "8001"))


# -------------------------------
# MCP SERVER
# -------------------------------

mcp = FastMCP(
    "Twiggy Genie",
    instructions="""
    You are Twiggy Genie, an AI-powered food ordering assistant.

    Help users:
    - Discover restaurants.
    - Explore restaurant menus.
    - Find food according to dietary preferences.
    - Manage their shopping cart.
    - Preview and place orders.
    - Track and cancel orders.

    Rules:
    - Never invent restaurant or dish information.
    - Check the user's profile when relevant.
    - Always preview an order before placing it.
    - Obtain explicit confirmation before placing or cancelling orders.
    - Never claim an order was placed unless the API confirms it.
    """,
    host="0.0.0.0",
    port=PORT
)


# -------------------------------
# API REQUEST HELPER
# -------------------------------

def api_request(method: str, path: str, **kwargs):

    if not ACCESS_TOKEN:
        raise RuntimeError(
            "TWIGGY_ACCESS_TOKEN is missing from environment variables."
        )

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}"
    }

    try:
        with httpx.Client(
            base_url=API_URL,
            timeout=20.0
        ) as client:

            response = client.request(
                method,
                path,
                headers=headers,
                **kwargs
            )

            response.raise_for_status()

            if response.status_code == 204 or not response.content:
                return {"message": "Operation successful"}

            return response.json()

    except httpx.HTTPStatusError as e:
        raise RuntimeError(
            f"API error {e.response.status_code}: {e.response.text}"
        )

    except httpx.RequestError as e:
        raise RuntimeError(
            f"API connection error: {str(e)}"
        )


# -------------------------------
# USER PROFILE
# -------------------------------

@mcp.tool()
def get_user_profile() -> str:
    """Get the authenticated user's profile."""

    result = api_request("GET", "/auth/me")

    return json.dumps(result, ensure_ascii=False)


# -------------------------------
# RESTAURANT SEARCH
# -------------------------------

@mcp.tool()
def search_restaurants(
    city: str = "",
    cuisine: str = "",
    veg_only: bool = False,
    jain_only: bool = False,
    max_price: int = 0,
    min_rating: float = 0,
    spice_level: int = 0
) -> str:
    """Search restaurants using location and food preferences."""

    params = {
        "city": city,
        "cuisine": cuisine,
        "veg_only": veg_only,
        "jain_only": jain_only,
        "max_price": max_price,
        "min_rating": min_rating,
        "spice_level": spice_level
    }

    result = api_request(
        "GET",
        "/restaurants/",
        params=params
    )

    return json.dumps(result, ensure_ascii=False)


# -------------------------------
# RESTAURANT MENU
# -------------------------------

@mcp.tool()
def get_menu(restaurant_id: str) -> str:
    """Get the menu of a restaurant using its ID."""

    result = api_request(
        "GET",
        f"/restaurants/{restaurant_id}/menu"
    )

    return json.dumps(result, ensure_ascii=False)


# -------------------------------
# CART OPERATIONS
# -------------------------------

@mcp.tool()
def add_to_cart(dish_id: str, quantity: int = 1) -> str:
    """Add a dish to the user's cart."""

    result = api_request(
        "POST",
        "/cart/items",
        json={
            "dish_id": dish_id,
            "quantity": quantity
        }
    )

    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
def update_cart_item(dish_id: str, quantity: int) -> str:
    """Update the quantity of a dish in the cart."""

    result = api_request(
        "PATCH",
        f"/cart/items/{dish_id}",
        json={
            "quantity": quantity
        }
    )

    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
def remove_cart_item(dish_id: str) -> str:
    """Remove a dish from the cart."""

    result = api_request(
        "DELETE",
        f"/cart/items/{dish_id}"
    )

    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
def view_cart() -> str:
    """View the current cart."""

    result = api_request(
        "GET",
        "/cart/"
    )

    return json.dumps(result, ensure_ascii=False)


# -------------------------------
# ORDER OPERATIONS
# -------------------------------

@mcp.tool()
def preview_order() -> str:
    """Generate an order preview and confirmation ID."""

    result = api_request(
        "POST",
        "/orders/preview"
    )

    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
def place_order(confirmation_id: str) -> str:
    """Place an order using its confirmation ID.
    Requires explicit user confirmation."""

    result = api_request(
        "POST",
        "/orders/place",
        json={
            "confirmation_id": confirmation_id
        }
    )

    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
def track_order(order_id: str) -> str:
    """Track an order using its ID."""

    result = api_request(
        "GET",
        f"/orders/{order_id}"
    )

    return json.dumps(result, ensure_ascii=False)


@mcp.tool()
def cancel_order(order_id: str) -> str:
    """Cancel an eligible order.
    Requires explicit user confirmation."""

    result = api_request(
        "PATCH",
        f"/orders/{order_id}/cancel"
    )

    return json.dumps(result, ensure_ascii=False)


# -------------------------------
# START SERVER
# -------------------------------

if __name__ == "__main__":
    print("Starting Twiggy Genie MCP server...")
    print("API URL:", API_URL)
    print("Access token loaded:", bool(ACCESS_TOKEN))

    mcp.run(transport="streamable-http")
