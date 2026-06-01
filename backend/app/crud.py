from .models import utc_now

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import models, schemas


class DuplicateStockSymbolError(Exception):
    pass


def create_stock(db: Session, stock: schemas.StockCreate) -> models.Stock:
    db_stock = models.Stock(**stock.model_dump())
    db.add(db_stock)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise DuplicateStockSymbolError from exc
    db.refresh(db_stock)
    return db_stock


def list_stocks(db: Session) -> list[models.Stock]:
    return db.query(models.Stock).order_by(models.Stock.id).all()


def get_stock(db: Session, stock_id: int) -> models.Stock | None:
    return db.get(models.Stock, stock_id)


def update_stock(db: Session, db_stock: models.Stock, stock: schemas.StockUpdate) -> models.Stock:
    for key, value in stock.model_dump().items():
        setattr(db_stock, key, value)
    db_stock.updated_at = utc_now()
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise DuplicateStockSymbolError from exc
    db.refresh(db_stock)
    return db_stock


def delete_stock(db: Session, db_stock: models.Stock) -> None:
    db.delete(db_stock)
    db.commit()
