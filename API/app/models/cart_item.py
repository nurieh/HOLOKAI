from sqlalchemy import BigInteger, Column, ForeignKey, Integer, TIMESTAMP, UniqueConstraint, text
from sqlalchemy.dialects import mysql

from app.database.connection import Base

UNSIGNED_BIGINT = BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql").with_variant(Integer, "sqlite")
UNSIGNED_INT = Integer().with_variant(mysql.INTEGER(unsigned=True), "mysql")


class CartItem(Base):
    __tablename__ = "cart_items"
    __table_args__ = (UniqueConstraint("cart_id", "product_id", name="uk_cart_items_cart_product"),)

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    cart_id = Column(UNSIGNED_BIGINT, ForeignKey("carts.id", onupdate="CASCADE", ondelete="CASCADE", name="fk_cart_items_cart_id"), nullable=False)
    product_id = Column(UNSIGNED_BIGINT, ForeignKey("products.id", onupdate="CASCADE", ondelete="RESTRICT", name="fk_cart_items_product_id"), nullable=False)
    quantity = Column(UNSIGNED_INT, nullable=False)
    created_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"))
