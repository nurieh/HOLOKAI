from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    TIMESTAMP,
    text,
)
from sqlalchemy.dialects import mysql

from app.database.connection import Base


UNSIGNED_BIGINT = (
    BigInteger()
    .with_variant(mysql.BIGINT(unsigned=True), "mysql")
    .with_variant(Integer, "sqlite")
)
UNSIGNED_INTEGER = Integer().with_variant(mysql.INTEGER(unsigned=True), "mysql")


class Product(Base):
    __tablename__ = "products"

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    category_id = Column(
        UNSIGNED_BIGINT,
        ForeignKey(
            "categories.id",
            onupdate="CASCADE",
            ondelete="RESTRICT",
            name="fk_products_category_id",
        ),
        nullable=False,
    )
    name = Column(String(180), nullable=False)
    sku = Column(String(80), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    stock = Column(UNSIGNED_INTEGER, nullable=False, server_default=text("0"))
    status = Column(
        Enum("ACTIVE", "INACTIVE", "OUT_OF_STOCK", name="product_status"),
        nullable=False,
        server_default=text("'ACTIVE'"),
    )
    is_featured = Column(Boolean, nullable=True, server_default=text("FALSE"))
    is_new = Column(Boolean, nullable=True, server_default=text("FALSE"))
    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    updated_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
        server_onupdate=text("CURRENT_TIMESTAMP"),
    )
