from typing import List, Optional

from pydantic import BaseModel, ConfigDict, model_validator


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    sku: str
    name: str
    brand: str
    color: Optional[str] = None
    size: Optional[str] = None
    mrp: float
    price: float
    quantity: int

    @model_validator(mode="before")
    @classmethod
    def flatten_brand_relation(cls, data):
        """Convert ORM Product (brand is a relationship) into a flat dict."""
        if isinstance(data, dict):
            return data
        return {
            "sku": data.sku,
            "name": data.name,
            "brand": data.brand.name if data.brand else "",
            "color": data.color,
            "size": data.size,
            "mrp": data.mrp,
            "price": data.price,
            "quantity": data.quantity,
        }


class FailedRow(BaseModel):
    row: int
    error: str
    data: dict


class UploadResponse(BaseModel):
    stored: int
    failed: List[FailedRow]
