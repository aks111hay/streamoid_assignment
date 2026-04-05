import os


class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./products.db")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    app_title: str = "Streamoid Product Catalog API"
    app_description: str = (
        "Backend service for uploading, validating, and querying seller product catalogs."
    )
    app_version: str = "1.0.0"


settings = Settings()
