
from decimal import Decimal
from urllib.parse import quote

from pydantic import BaseModel, ConfigDict, computed_field


class CatalogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    image: str
    sweetness: bool

    calories: Decimal
    protein: Decimal
    fat: Decimal
    carbs: Decimal
    density: Decimal

    color: str | None

    breakfast: bool
    lunch: bool
    dinner: bool

    nova1: bool
    nova2: bool
    nova3: bool
    nova4: bool

    @computed_field
    @property
    def image_url(self) -> str:
        return f"/static/{quote(self.image, safe='/')}"


class ProductResponse(CatalogResponse):
    product_id: int
    color: str
    lunch_dessert: bool
    dinner_dessert: bool


class DrinkResponse(CatalogResponse):
    drink_id: int
