from sqlalchemy import BigInteger, Column, ForeignKey, Integer, TIMESTAMP, text
from sqlalchemy.dialects import mysql

from app.database.connection import Base

UNSIGNED_BIGINT = BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql").with_variant(Integer, "sqlite")


class Favorite(Base):
    __tablename__ = "favorites"

    user_id = Column(UNSIGNED_BIGINT, ForeignKey("users.id", onupdate="CASCADE", ondelete="CASCADE", name="fk_favorites_user_id"), primary_key=True)
    product_id = Column(UNSIGNED_BIGINT, ForeignKey("products.id", onupdate="CASCADE", ondelete="CASCADE", name="fk_favorites_product_id"), primary_key=True)
    created_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"))

    @property
    def id(self):
        # Preserve the legacy response field with a stable resource identifier.
        return self.product_id
