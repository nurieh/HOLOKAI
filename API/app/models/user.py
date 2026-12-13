from sqlalchemy import BigInteger, Column, Enum, Integer, String, TIMESTAMP, text
from sqlalchemy.dialects import mysql

from app.database.connection import Base

UNSIGNED_BIGINT = BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql").with_variant(Integer, "sqlite")


class User(Base):
    __tablename__ = "users"

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    first_name = Column(String(80), nullable=False)
    last_name = Column(String(120), nullable=True)
    email = Column(String(190), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    phone = Column(String(25), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    role = Column(Enum("CUSTOMER", "ADMIN", name="user_role"), nullable=False, server_default=text("'CUSTOMER'"))
    status = Column(Enum("ACTIVE", "INACTIVE", "BLOCKED", name="user_status"), nullable=False, server_default=text("'ACTIVE'"))
    created_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"), server_onupdate=text("CURRENT_TIMESTAMP"))
