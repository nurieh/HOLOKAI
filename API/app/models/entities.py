"""Modelos SQLAlchemy alineados con DOCUMENTACION/MEMORIA/holokai_database.sql."""

from datetime import datetime
from decimal import Decimal
from enum import Enum

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Computed,
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    Numeric,
    String,
    Text,
    TIMESTAMP,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base
from app.schemas.cart import CartStatus
from app.schemas.coupon import CouponDiscountType
from app.schemas.event import (
    EventPaymentStatus,
    EventRegistrationStatus,
    EventStatus,
    EventType,
)
from app.schemas.order import OrderStatus
from app.schemas.payment import PaymentMethod, PaymentStatus
from app.schemas.product import ProductStatus
from app.schemas.stock_movement import StockMovementType
from app.schemas.user import UserRole, UserStatus


ID_TYPE = BigInteger().with_variant(Integer, "sqlite")


def enum_column(enum_class: type[Enum], name: str):
    return SqlEnum(
        enum_class,
        name=name,
        values_callable=lambda members: [member.value for member in members],
        native_enum=True,
        validate_strings=True,
    )


class User(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("first_name IS NOT NULL AND email IS NOT NULL AND password_hash IS NOT NULL"),)

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str | None] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(190), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(25))
    avatar_url: Mapped[str | None] = mapped_column(String(500))
    role: Mapped[UserRole] = mapped_column(enum_column(UserRole, "user_role"), nullable=False, default=UserRole.CUSTOMER, server_default="CUSTOMER")
    status: Mapped[UserStatus] = mapped_column(enum_column(UserStatus, "user_status"), nullable=False, default=UserStatus.ACTIVE, server_default="ACTIVE")
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())


class Address(Base):
    __tablename__ = "addresses"
    __table_args__ = (UniqueConstraint("default_user_id", name="uk_addresses_one_default"),)

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("users.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    recipient_name: Mapped[str] = mapped_column(String(160), nullable=False)
    phone: Mapped[str] = mapped_column(String(25), nullable=False)
    street: Mapped[str] = mapped_column(String(220), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    postal_code: Mapped[str] = mapped_column(String(15), nullable=False)
    province: Mapped[str] = mapped_column(String(100), nullable=False)
    country: Mapped[str] = mapped_column(String(100), nullable=False, server_default="España")
    is_default: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("0"))
    default_user_id: Mapped[int | None] = mapped_column(ID_TYPE, Computed("CASE WHEN is_default = TRUE THEN user_id ELSE NULL END", persisted=True))
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text)
    image_url: Mapped[str | None] = mapped_column(String(500))
    parent_id: Mapped[int | None] = mapped_column(ID_TYPE, ForeignKey("categories.id", onupdate="CASCADE", ondelete="SET NULL"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("1"))
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())


class Coupon(Base):
    __tablename__ = "coupons"
    __table_args__ = (
        CheckConstraint("discount_value > 0"),
        CheckConstraint("min_purchase >= 0"),
        CheckConstraint("discount_type <> 'PERCENTAGE' OR discount_value <= 100"),
        CheckConstraint("max_uses IS NULL OR used_count <= max_uses"),
        CheckConstraint("start_date IS NULL OR end_date IS NULL OR start_date < end_date"),
    )

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(String(255))
    discount_type: Mapped[CouponDiscountType] = mapped_column(enum_column(CouponDiscountType, "coupon_discount_type"), nullable=False)
    discount_value: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    min_purchase: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default="0.00")
    max_uses: Mapped[int | None] = mapped_column(Integer)
    used_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    start_date: Mapped[datetime | None] = mapped_column(DateTime)
    end_date: Mapped[datetime | None] = mapped_column(DateTime)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("1"))
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())


class Product(Base):
    __tablename__ = "products"
    __table_args__ = (CheckConstraint("price >= 0"),)

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("categories.id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    sku: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    stock: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    status: Mapped[ProductStatus] = mapped_column(enum_column(ProductStatus, "product_status"), nullable=False, default=ProductStatus.ACTIVE, server_default="ACTIVE")
    is_featured: Mapped[bool] = mapped_column(Boolean, server_default=text("0"))
    is_new: Mapped[bool] = mapped_column(Boolean, server_default=text("0"))
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())


class ProductImage(Base):
    __tablename__ = "product_images"
    __table_args__ = (UniqueConstraint("main_product_id", name="uk_product_images_main"),)

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("products.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    image_url: Mapped[str] = mapped_column(String(500), nullable=False)
    is_main: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("0"))
    main_product_id: Mapped[int | None] = mapped_column(ID_TYPE, Computed("CASE WHEN is_main = TRUE THEN product_id ELSE NULL END", persisted=True))
    position: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())


class Cart(Base):
    __tablename__ = "carts"
    __table_args__ = (UniqueConstraint("active_user_id", name="uk_carts_active_user"),)

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("users.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    status: Mapped[CartStatus] = mapped_column(enum_column(CartStatus, "cart_status"), nullable=False, default=CartStatus.ACTIVE, server_default="ACTIVE")
    active_user_id: Mapped[int | None] = mapped_column(ID_TYPE, Computed("CASE WHEN status = 'ACTIVE' THEN user_id ELSE NULL END", persisted=True))
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())


class CartItem(Base):
    __tablename__ = "cart_items"
    __table_args__ = (UniqueConstraint("cart_id", "product_id", name="uk_cart_items_cart_product"), CheckConstraint("quantity > 0"))

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    cart_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("carts.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    product_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("products.id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())


class Favorite(Base):
    __tablename__ = "favorites"

    user_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("users.id", onupdate="CASCADE", ondelete="CASCADE"), primary_key=True)
    product_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("products.id", onupdate="CASCADE", ondelete="CASCADE"), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (CheckConstraint("subtotal >= 0"), CheckConstraint("discount >= 0 AND discount <= subtotal"), CheckConstraint("shipping_cost >= 0"), CheckConstraint("total = subtotal - discount + shipping_cost"))

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    order_number: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    user_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("users.id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    coupon_id: Mapped[int | None] = mapped_column(ID_TYPE, ForeignKey("coupons.id", onupdate="CASCADE", ondelete="SET NULL"))
    recipient_name: Mapped[str] = mapped_column(String(160), nullable=False)
    phone: Mapped[str] = mapped_column(String(25), nullable=False)
    street: Mapped[str] = mapped_column(String(220), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    postal_code: Mapped[str] = mapped_column(String(15), nullable=False)
    province: Mapped[str] = mapped_column(String(100), nullable=False)
    country: Mapped[str] = mapped_column(String(100), nullable=False, server_default="España")
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    discount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default="0.00")
    shipping_cost: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default="0.00")
    total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[OrderStatus] = mapped_column(enum_column(OrderStatus, "order_status"), nullable=False, default=OrderStatus.PENDING, server_default="PENDING")
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())


class OrderItem(Base):
    __tablename__ = "order_items"
    __table_args__ = (CheckConstraint("unit_price >= 0"), CheckConstraint("quantity > 0"), CheckConstraint("subtotal = unit_price * quantity"))

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("orders.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    product_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("products.id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    product_name: Mapped[str] = mapped_column(String(180), nullable=False)
    product_sku: Mapped[str] = mapped_column(String(80), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (CheckConstraint("amount >= 0"),)

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("orders.id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    payment_method: Mapped[PaymentMethod] = mapped_column(enum_column(PaymentMethod, "payment_method"), nullable=False, default=PaymentMethod.SIMULATED, server_default="SIMULATED")
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[PaymentStatus] = mapped_column(enum_column(PaymentStatus, "payment_status"), nullable=False, default=PaymentStatus.PENDING, server_default="PENDING")
    transaction_reference: Mapped[str | None] = mapped_column(String(120), unique=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())


class StockMovement(Base):
    __tablename__ = "stock_movements"
    __table_args__ = (CheckConstraint("quantity > 0"),)

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("products.id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    user_id: Mapped[int | None] = mapped_column(ID_TYPE, ForeignKey("users.id", onupdate="CASCADE", ondelete="SET NULL"))
    movement_type: Mapped[StockMovementType] = mapped_column(enum_column(StockMovementType, "stock_movement_type"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    previous_stock: Mapped[int] = mapped_column(Integer, nullable=False)
    new_stock: Mapped[int] = mapped_column(Integer, nullable=False)
    reason: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())


class CouponRedemption(Base):
    __tablename__ = "coupon_redemptions"
    __table_args__ = (UniqueConstraint("coupon_id", "user_id", name="uk_coupon_redemptions_coupon_user"), UniqueConstraint("order_id", name="uk_coupon_redemptions_order"), CheckConstraint("discount_applied >= 0"))

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    coupon_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("coupons.id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    user_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("users.id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    order_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("orders.id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    discount_applied: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    redeemed_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (CheckConstraint("max_participants > 0"), CheckConstraint("entry_fee >= 0"), CheckConstraint("end_date IS NULL OR event_date < end_date"))

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    event_type: Mapped[EventType] = mapped_column(enum_column(EventType, "event_type"), nullable=False, default=EventType.TOURNAMENT, server_default="TOURNAMENT")
    game_name: Mapped[str | None] = mapped_column(String(100))
    image_url: Mapped[str | None] = mapped_column(String(500))
    location: Mapped[str] = mapped_column(String(220), nullable=False)
    event_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_date: Mapped[datetime | None] = mapped_column(DateTime)
    max_participants: Mapped[int] = mapped_column(Integer, nullable=False)
    entry_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default="0.00")
    prize_description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[EventStatus] = mapped_column(enum_column(EventStatus, "event_status"), nullable=False, default=EventStatus.DRAFT, server_default="DRAFT")
    created_by: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("users.id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())


class EventRegistration(Base):
    __tablename__ = "event_registrations"
    __table_args__ = (UniqueConstraint("event_id", "user_id", name="uk_event_registrations_event_user"),)

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("events.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(ID_TYPE, ForeignKey("users.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    registration_date: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())
    status: Mapped[EventRegistrationStatus] = mapped_column(enum_column(EventRegistrationStatus, "event_registration_status"), nullable=False, default=EventRegistrationStatus.CONFIRMED, server_default="CONFIRMED")
    payment_status: Mapped[EventPaymentStatus] = mapped_column(enum_column(EventPaymentStatus, "event_payment_status"), nullable=False, default=EventPaymentStatus.NOT_REQUIRED, server_default="NOT_REQUIRED")


class EventResult(Base):
    __tablename__ = "event_results"
    __table_args__ = (
        ForeignKeyConstraint(["event_id", "user_id"], ["event_registrations.event_id", "event_registrations.user_id"], onupdate="CASCADE", ondelete="CASCADE", name="fk_event_results_registration"),
        UniqueConstraint("event_id", "user_id", name="uk_event_results_event_user"),
        UniqueConstraint("event_id", "position", name="uk_event_results_event_position"),
        CheckConstraint("position > 0"),
        CheckConstraint("points >= 0"),
    )

    id: Mapped[int] = mapped_column(ID_TYPE, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ID_TYPE, nullable=False)
    user_id: Mapped[int] = mapped_column(ID_TYPE, nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    points: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False, server_default="0.00")
    prize: Mapped[str | None] = mapped_column(String(180))
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp())
