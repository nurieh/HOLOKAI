from sqlalchemy import BigInteger, Column, Enum, ForeignKey, Integer, TIMESTAMP, text
from sqlalchemy.dialects import mysql

from app.database.connection import Base

UNSIGNED_BIGINT = BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql").with_variant(Integer, "sqlite")


class Cart(Base):
    __tablename__ = "carts"

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    user_id = Column(UNSIGNED_BIGINT, ForeignKey("users.id", onupdate="CASCADE", ondelete="CASCADE", name="fk_carts_user_id"), nullable=False)
    status = Column(Enum("ACTIVE", "CONVERTED", "ABANDONED", name="cart_status"), nullable=False, server_default=text("'ACTIVE'"))
    # active_user_id is a generated MySQL column and must not be written by the ORM.
    created_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"), server_onupdate=text("CURRENT_TIMESTAMP"))
