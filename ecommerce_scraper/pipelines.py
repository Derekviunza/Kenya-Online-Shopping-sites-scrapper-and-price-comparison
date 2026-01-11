import os
import logging

from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError


class PostgresPipeline:
    """
    Writes items to Postgres if DATABASE_URL is reachable.
    If DB is not reachable, it auto-disables so FEEDS output still works.
    """

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.engine = None
        self.enabled = False

    @classmethod
    def from_crawler(cls, crawler):
        return cls()

    def open_spider(self, spider):
        db_url = os.getenv("DATABASE_URL")  # optional
        if not db_url:
            self.logger.warning("DATABASE_URL not set -> DB pipeline disabled (file exports still work).")
            self.enabled = False
            return

        try:
            self.engine = create_engine(db_url, pool_pre_ping=True)
            with self.engine.begin() as conn:
                conn.execute(
                    text(
                        """
                        CREATE TABLE IF NOT EXISTS products (
                            id SERIAL PRIMARY KEY,
                            source TEXT,
                            title TEXT,
                            price DOUBLE PRECISION,
                            currency TEXT,
                            url TEXT UNIQUE,
                            match_key TEXT
                        );
                        """
                    )
                )
            self.enabled = True
            self.logger.info("Connected to Postgres; DB pipeline enabled.")
        except OperationalError as e:
            self.logger.warning("Postgres not reachable -> DB pipeline disabled. Error: %s", e)
            self.enabled = False

    def close_spider(self, spider):
        if self.engine:
            self.engine.dispose()

    def process_item(self, item, spider):
        if not self.enabled:
            return item

        try:
            with self.engine.begin() as conn:
                conn.execute(
                    text(
                        """
                        INSERT INTO products (source, title, price, currency, url, match_key)
                        VALUES (:source, :title, :price, :currency, :url, :match_key)
                        ON CONFLICT (url) DO UPDATE SET
                            source=EXCLUDED.source,
                            title=EXCLUDED.title,
                            price=EXCLUDED.price,
                            currency=EXCLUDED.currency,
                            match_key=EXCLUDED.match_key
                        """
                    ),
                    dict(item),
                )
        except Exception as e:
            self.logger.warning("DB insert failed: %s", e)

        return item
