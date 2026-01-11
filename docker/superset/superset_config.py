import os

# A simple config that points Superset's metadata DB at Postgres
# (instead of the default sqlite). This keeps everything inside the same Postgres
# instance used by the scraper.

SUPERSET_SECRET_KEY = os.getenv("SUPERSET_SECRET_KEY", "change-me")

DB_HOST = os.getenv("SUPERSET_DB_HOST", "db")
DB_PORT = os.getenv("SUPERSET_DB_PORT", "5432")
DB_NAME = os.getenv("SUPERSET_DB_NAME", "ecom_db")
DB_USER = os.getenv("SUPERSET_DB_USER", "ecom_user")
DB_PASSWORD = os.getenv("SUPERSET_DB_PASSWORD", "ecom_password")

SQLALCHEMY_DATABASE_URI = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Make superset work behind docker dev environments
ENABLE_PROXY_FIX = True
