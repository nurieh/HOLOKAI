from sqlalchemy import BigInteger, Column, ForeignKey, Integer, Numeric, TIMESTAMP, UniqueConstraint, text
from sqlalchemy.dialects import mysql

from app.database.connection import Base

UNSIGNED_BIGINT = BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql").with_variant(Integer, "sqlite")


class CouponRedemption(Base):
    __tablename__ = "coupon_redemptions"
    __table_args__ = (
        UniqueConstraint("coupon_id", "user_id", name="uk_coupon_redemptions_coupon_user"),
        UniqueConstraint("order_id", name="uk_coupon_redemptions_order"),
    )

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    coupon_id = Column(UNSIGNED_BIGINT, ForeignKey("coupons.id", onupdate="CASCADE", ondelete="RESTRICT", name="fk_coupon_redemptions_coupon_id"), nullable=False)
    user_id = Column(UNSIGNED_BIGINT, ForeignKey("users.id", onupdate="CASCADE", ondelete="RESTRICT", name="fk_coupon_redemptions_user_id"), nullable=False)
    order_id = Column(UNSIGNED_BIGINT, ForeignKey("orders.id", onupdate="CASCADE", ondelete="RESTRICT", name="fk_coupon_redemptions_order_id"), nullable=False)
    discount_applied = Column(Numeric(10, 2), nullable=False)
    redeemed_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"))
