import csv
import io
import logging
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)

REQUIRED_FIELDS = {"sku", "name", "brand", "mrp", "price"}


def validate_row(row: Dict[str, str], row_num: int) -> Tuple[bool, str]:
    """
    Validate a single CSV row against business rules.
    Returns (is_valid, error_message).
    """
    for field in REQUIRED_FIELDS:
        if not row.get(field, "").strip():
            return False, f"Row {row_num}: Missing required field '{field}'"

    try:
        mrp = float(row["mrp"])
        if mrp < 0:
            return False, f"Row {row_num}: mrp must be a positive number, got '{row['mrp']}'"
    except ValueError:
        return False, f"Row {row_num}: Invalid mrp value '{row['mrp']}'"

    try:
        price = float(row["price"])
        if price < 0:
            return False, f"Row {row_num}: price must be a positive number, got '{row['price']}'"
    except ValueError:
        return False, f"Row {row_num}: Invalid price value '{row['price']}'"

    quantity_str = row.get("quantity", "0").strip()
    try:
        quantity = int(quantity_str) if quantity_str else 0
    except ValueError:
        return False, f"Row {row_num}: Invalid quantity value '{quantity_str}' (must be a whole number)"

    if price > mrp:
        return False, f"Row {row_num}: price ({price}) must be ≤ mrp ({mrp})"

    if quantity < 0:
        return False, f"Row {row_num}: quantity must be ≥ 0, got {quantity}"

    return True, ""


def parse_csv(content: bytes) -> Tuple[List[dict], List[dict]]:
    """
    Parse CSV bytes into validated product dicts.
    Returns (valid_products, failed_rows).
    """
    valid_products: List[dict] = []
    failed_rows: List[dict] = []

    logger.info("Parsing CSV (%d bytes)", len(content))

    text = content.decode("utf-8-sig").strip()
    if not text:
        logger.warning("CSV content is empty — nothing to parse")
        return valid_products, failed_rows

    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        logger.warning("CSV has no headers — cannot parse")
        return valid_products, failed_rows

    logger.debug("CSV headers detected: %s", list(reader.fieldnames))

    for row_num, raw_row in enumerate(reader, start=2):
        row = {
            k.strip().lower(): (v.strip() if v else "")
            for k, v in raw_row.items()
            if k is not None
        }

        is_valid, error = validate_row(row, row_num)

        if is_valid:
            quantity_str = row.get("quantity", "0").strip()
            valid_products.append({
                "sku": row["sku"],
                "name": row["name"],
                "brand": row["brand"],
                "color": row.get("color") or None,
                "size": row.get("size") or None,
                "mrp": float(row["mrp"]),
                "price": float(row["price"]),
                "quantity": int(quantity_str) if quantity_str else 0,
            })
        else:
            logger.warning("Invalid row skipped — %s", error)
            failed_rows.append({"row": row_num, "error": error, "data": dict(row)})

    logger.info(
        "CSV parse complete: %d valid, %d invalid",
        len(valid_products),
        len(failed_rows),
    )
    return valid_products, failed_rows
