import os

DATABASE_CONFIG = {
    "dbname":   os.environ.get("DB_NAME", "ecommerce_database"),
    "user":     os.environ.get("DB_USER", "postgres"),
    "password": os.environ.get("DB_PASSWORD", "changeme"),
    "host":     os.environ.get("DB_HOST", "localhost"),
    "port":     int(os.environ.get("DB_PORT", 5432)),
}