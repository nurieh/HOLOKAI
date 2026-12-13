from sqlalchemy import BigInteger, Column, Enum, ForeignKey, Integer, Numeric, String, TIMESTAMP, text
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import relationship

from app.database.connection import Base

UNSIGNED_BIGINT = BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql").with_variant(Integer, "sqlite")
UNSIGNED_INT = Integer().with_variant(mysql.INTEGER(unsigned=True), "mysql")


class Order(Base):
    __tablename__ = "orders"

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    order_number = Column(String(40), nullable=False, unique=True)
    user_id = Column(UNSIGNED_BIGINT, ForeignKey("users.id", onupdate="CASCADE", ondelete="RESTRICT", name="fk_orders_user_id"), nullable=False)
    coupon_id = Column(UNSIGNED_BIGINT, ForeignKey("coupons.id", onupdate="CASCADE", ondelete="SET NULL", name="fk_orders_coupon_id"), nullable=True)
    recipient_name = Column(String(160), nullable=False)
    phone = Column(String(25), nullable=False)
    street = Column(String(220), nullable=False)
    city = Column(String(100), nullable=False)
    postal_code = Column(String(15), nullable=False)
    province = Column(String(100), nullable=False)
    country = Column(String(100), nullable=False, server_default=text("'España'"))
    subtotal = Column(Numeric(10, 2), nullable=False)
    discount = Column(Numeric(10, 2), nullable=False, server_default=text("0.00"))
    shipping_cost = Column(Numeric(10, 2), nullable=False, server_default=text("0.00"))
    total = Column(Numeric(10, 2), nullable=False)
    status = Column(Enum("PENDING", "CONFIRMED", "PREPARING", "SHIPPED", "DELIVERED", "CANCELLED", name="order_status"), nullable=False, server_default=text("'PENDING'"))
    created_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"), server_onupdate=text("CURRENT_TIMESTAMP"))
    items = relationship("OrderItem", back_populates="order", order_by="OrderItem.id", lazy="selectin")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    order_id = Column(UNSIGNED_BIGINT, ForeignKey("orders.id", onupdate="CASCADE", ondelete="CASCADE", name="fk_order_items_order_id"), nullable=False)
    product_id = Column(UNSIGNED_BIGINT, ForeignKey("products.id", onupdate="CASCADE", ondelete="RESTRICT", name="fk_order_items_product_id"), nullable=False)
    product_name = Column(String(180), nullable=False)
    product_sku = Column(String(80), nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    quantity = Column(UNSIGNED_INT, nullable=False)
    subtotal = Column(Numeric(10, 2), nullable=False)
    order = relationship("Order", back_populates="items")
