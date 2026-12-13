from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    ForeignKey,
    Integer,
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


class Category(Base):
    __tablename__ = "categories"

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)
    parent_id = Column(
        UNSIGNED_BIGINT,
        ForeignKey(
            "categories.id",
            onupdate="CASCADE",
            ondelete="SET NULL",
            name="fk_categories_parent_id",
        ),
        nullable=True,
    )
    is_active = Column(Boolean, nullable=False, server_default=text("TRUE"))
    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=text("CURRENT_TIMESTAMP"),
    )
