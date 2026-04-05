import logging
from typing import List, Optional

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.brand import Brand
from app.models.product import Product

logger = logging.getLogger(__name__)


# ── Lookup helpers ────────────────────────────────────────────────────────────

def _get_or_create_brand(db: Session, name: str) -> Brand:
    """Return the existing Brand row or insert and flush a new one."""
    brand = db.query(Brand).filter(Brand.name == name).first()
    if not brand:
        brand = Brand(name=name)
        db.add(brand)
        db.flush()
        logger.debug("Created new brand: '%s'", name)
    return brand


# ── Product operations ────────────────────────────────────────────────────────

def upsert_products(db: Session, products: List[dict]) -> int:
    """Insert or update products, resolving brand name to a FK id."""
    logger.info("Upserting %d product(s) into the database", len(products))
    stored = 0

    try:
        for data in products:
            brand = _get_or_create_brand(db, data["brand"])

            existing = db.query(Product).filter(Product.sku == data["sku"]).first()
            if existing:
                existing.name = data["name"]
                existing.brand_id = brand.id
                existing.color = data.get("color")
                existing.size = data.get("size")
                existing.mrp = data["mrp"]
                existing.price = data["price"]
                existing.quantity = data["quantity"]
                logger.debug("Updated product SKU='%s'", data["sku"])
            else:
                db.add(Product(
                    sku=data["sku"],
                    name=data["name"],
                    brand_id=brand.id,
                    color=data.get("color"),
                    size=data.get("size"),
                    mrp=data["mrp"],
                    price=data["price"],
                    quantity=data["quantity"],
                ))
                logger.debug("Inserted new product SKU='%s'", data["sku"])
            stored += 1

        db.commit()
        logger.info("Upsert committed: %d product(s) saved", stored)

    except SQLAlchemyError:
        db.rollback()
        logger.error("Database error during upsert — transaction rolled back", exc_info=True)
        raise

    return stored


def get_products(db: Session, page: int = 1, limit: int = 10) -> List[Product]:
    logger.debug("Fetching products: page=%d, limit=%d", page, limit)
    offset = (page - 1) * limit
    results = db.query(Product).offset(offset).limit(limit).all()
    logger.debug("Fetched %d product(s)", len(results))
    return results


def search_products(
    db: Session,
    brand: Optional[str] = None,
    color: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
) -> List[Product]:
    active_filters = {
        k: v for k, v in
        {"brand": brand, "color": color, "minPrice": min_price, "maxPrice": max_price}.items()
        if v is not None
    }
    logger.debug("Searching products with filters: %s", active_filters)

    query = db.query(Product)

    if brand:
        brand_ids = db.query(Brand.id).filter(Brand.name.ilike(f"%{brand}%")).scalar_subquery()
        query = query.filter(Product.brand_id.in_(brand_ids))
    if color:
        query = query.filter(Product.color.ilike(f"%{color}%"))
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)

    results = query.all()
    logger.info("Search returned %d product(s) for filters: %s", len(results), active_filters)
    return results
