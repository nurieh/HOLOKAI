from sqlalchemy import BigInteger, Column, Enum, ForeignKey, Integer, String, TIMESTAMP, text
from sqlalchemy.dialects import mysql

from app.database.connection import Base

UNSIGNED_BIGINT = BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql").with_variant(Integer, "sqlite")
UNSIGNED_INT = Integer().with_variant(mysql.INTEGER(unsigned=True), "mysql")


class StockMovement(Base):
    __tablename__ = "stock_movements"

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    product_id = Column(UNSIGNED_BIGINT, ForeignKey("products.id", onupdate="CASCADE", ondelete="RESTRICT", name="fk_stock_movements_product_id"), nullable=False)
    user_id = Column(UNSIGNED_BIGINT, ForeignKey("users.id", onupdate="CASCADE", ondelete="SET NULL", name="fk_stock_movements_user_id"), nullable=True)
    movement_type = Column(Enum("ENTRY", "SALE", "RETURN", "ADJUSTMENT", name="stock_movement_type"), nullable=False)
    quantity = Column(UNSIGNED_INT, nullable=False)
    previous_stock = Column(UNSIGNED_INT, nullable=False)
    new_stock = Column(UNSIGNED_INT, nullable=False)
    reason = Column(String(255), nullable=True)
    created_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"))
