
from fastapi import APIRouter
from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import Product, Drink
from app.schemas.catalog import (
    ProductResponse,
    DrinkResponse,
)


router = APIRouter(
    prefix="/api/v1",
    tags=["Catalogs"],
)


@router.get(
    "/products",
    response_model=list[ProductResponse],
)
def get_products() -> list[ProductResponse]:
    with SessionLocal() as db:
        statement = select(Product).order_by(
            Product.product_id
        )

        products = db.scalars(statement).all()

        return [
            ProductResponse.model_validate(product)
            for product in products
        ]


@router.get(
    "/drinks",
    response_model=list[DrinkResponse],
)
def get_drinks() -> list[DrinkResponse]:
    with SessionLocal() as db:
        statement = select(Drink).order_by(
            Drink.drink_id
        )

        drinks = db.scalars(statement).all()

        return [
            DrinkResponse.model_validate(drink)
            for drink in drinks
        ]
