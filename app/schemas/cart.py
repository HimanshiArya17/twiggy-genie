from pydantic import BaseModel, Field


class AddToCartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=20)


class UpdateCartRequest(BaseModel):
    quantity: int = Field(ge=1, le=20)