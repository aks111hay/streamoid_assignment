import logging

from sqlalchemy.orm import Session

from app.db import repository
from app.schemas import UploadResponse
from app.services.csv_handler import parse_csv

logger = logging.getLogger(__name__)


def upload_products(content: bytes, db: Session) -> UploadResponse:
    """Parse, validate, and persist products from raw CSV bytes."""
    logger.info("Upload started (%d bytes)", len(content))

    valid_products, failed_rows = parse_csv(content)

    stored = 0
    if valid_products:
        stored = repository.upsert_products(db, valid_products)

    if failed_rows:
        logger.warning(
            "Upload finished with %d failed row(s): %s",
            len(failed_rows),
            [r["error"] for r in failed_rows],
        )
    else:
        logger.info("Upload complete: %d product(s) stored, 0 failed", stored)

    return UploadResponse(stored=stored, failed=failed_rows)
