from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db


router = APIRouter(prefix="/api/stocks", tags=["stocks"])


@router.post("", response_model=schemas.StockRead, status_code=status.HTTP_201_CREATED)
def create_stock(stock: schemas.StockCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_stock(db, stock)
    except crud.DuplicateStockSymbolError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="stock_symbol_exists") from exc


@router.get("", response_model=list[schemas.StockRead])
def list_stocks(db: Session = Depends(get_db)):
    return crud.list_stocks(db)


@router.get("/{stock_id}", response_model=schemas.StockRead)
def get_stock(stock_id: int, db: Session = Depends(get_db)):
    db_stock = crud.get_stock(db, stock_id)
    if db_stock is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="stock_not_found")
    return db_stock


@router.put("/{stock_id}", response_model=schemas.StockRead)
def update_stock(stock_id: int, stock: schemas.StockUpdate, db: Session = Depends(get_db)):
    db_stock = crud.get_stock(db, stock_id)
    if db_stock is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="stock_not_found")
    try:
        return crud.update_stock(db, db_stock, stock)
    except crud.DuplicateStockSymbolError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="stock_symbol_exists") from exc


@router.delete("/{stock_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_stock(stock_id: int, db: Session = Depends(get_db)):
    db_stock = crud.get_stock(db, stock_id)
    if db_stock is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="stock_not_found")
    crud.delete_stock(db, db_stock)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

