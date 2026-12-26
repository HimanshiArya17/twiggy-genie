from pydantic import BaseModel


class PlaceOrderRequest(BaseModel):
    confirmation_id: str