from sqlalchemy import BigInteger, Boolean, Column, DateTime, Enum, Integer, Numeric, String, TIMESTAMP, text
from sqlalchemy.dialects import mysql

from app.database.connection import Base

UNSIGNED_BIGINT = BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql").with_variant(Integer, "sqlite")
UNSIGNED_INT = Integer().with_variant(mysql.INTEGER(unsigned=True), "mysql")


class Coupon(Base):
    __tablename__ = "coupons"

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    code = Column(String(50), nullable=False, unique=True)
    description = Column(String(255), nullable=True)
    discount_type = Column(Enum("PERCENTAGE", "FIXED", name="coupon_discount_type"), nullable=False)
    discount_value = Column(Numeric(10, 2), nullable=False)
    min_purchase = Column(Numeric(10, 2), nullable=False, server_default=text("0.00"))
    max_uses = Column(UNSIGNED_INT, nullable=True)
    used_count = Column(UNSIGNED_INT, nullable=False, server_default=text("0"))
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    is_active = Column(Boolean, nullable=False, server_default=text("TRUE"))
    created_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"))
