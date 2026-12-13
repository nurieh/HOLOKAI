from sqlalchemy import BigInteger, Boolean, Column, ForeignKey, Integer, String, TIMESTAMP, text
from sqlalchemy.dialects import mysql

from app.database.connection import Base

UNSIGNED_BIGINT = BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql").with_variant(Integer, "sqlite")


class Address(Base):
    __tablename__ = "addresses"

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    user_id = Column(UNSIGNED_BIGINT, ForeignKey("users.id", onupdate="CASCADE", ondelete="CASCADE", name="fk_addresses_user_id"), nullable=False)
    recipient_name = Column(String(160), nullable=False)
    phone = Column(String(25), nullable=False)
    street = Column(String(220), nullable=False)
    city = Column(String(100), nullable=False)
    postal_code = Column(String(15), nullable=False)
    province = Column(String(100), nullable=False)
    country = Column(String(100), nullable=False, server_default=text("'España'"))
    is_default = Column(Boolean, nullable=True, server_default=text("FALSE"))
    # default_user_id is a generated MySQL column; application inserts never write it.
    created_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"))
