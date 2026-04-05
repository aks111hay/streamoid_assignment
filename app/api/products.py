import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.db import repository
from app.db.session import get_db
from app.schemas import ProductResponse, UploadResponse
from app.services import product_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    logger.info("POST /upload — filename='%s'", file.filename)

    if not file.filename or not file.filename.lower().endswith(".csv"):
        logger.warning("Rejected upload: not a CSV file (filename='%s')", file.filename)
        raise HTTPException(status_code=400, detail="Only .csv files are accepted")

    content = await file.read()
    if not content:
        logger.warning("Rejected upload: empty file (filename='%s')", file.filename)
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    return product_service.upload_products(content, db)


@router.get("/products", response_model=List[ProductResponse])
def list_products(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    limit: int = Query(10, ge=1, le=100, description="Results per page"),
    db: Session = Depends(get_db),
):
    logger.info("GET /products — page=%d, limit=%d", page, limit)
    return repository.get_products(db, page=page, limit=limit)


@router.get("/products/search", response_model=List[ProductResponse])
def search_products(
    brand: Optional[str] = Query(None, description="Filter by brand (partial match)"),
    color: Optional[str] = Query(None, description="Filter by color (partial match)"),
    minPrice: Optional[float] = Query(None, ge=0, description="Minimum price (inclusive)"),
    maxPrice: Optional[float] = Query(None, ge=0, description="Maximum price (inclusive)"),
    db: Session = Depends(get_db),
):
    logger.info(
        "GET /products/search — brand=%s, color=%s, minPrice=%s, maxPrice=%s",
        brand, color, minPrice, maxPrice,
    )

    if minPrice is not None and maxPrice is not None and minPrice > maxPrice:
        logger.warning(
            "Invalid price range: minPrice=%.2f > maxPrice=%.2f", minPrice, maxPrice
        )
        raise HTTPException(
            status_code=400, detail="minPrice must be less than or equal to maxPrice"
        )

    return repository.search_products(
        db, brand=brand, color=color, min_price=minPrice, max_price=maxPrice
    )
