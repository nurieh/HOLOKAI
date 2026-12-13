from sqlalchemy import BigInteger, Column, Enum, ForeignKey, Integer, Numeric, String, TIMESTAMP, text
from sqlalchemy.dialects import mysql

from app.database.connection import Base

UNSIGNED_BIGINT = BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql").with_variant(Integer, "sqlite")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    order_id = Column(UNSIGNED_BIGINT, ForeignKey("orders.id", onupdate="CASCADE", ondelete="RESTRICT", name="fk_payments_order_id"), nullable=False)
    payment_method = Column(Enum("CARD", "PAYPAL", "SIMULATED", name="payment_method"), nullable=False, server_default=text("'SIMULATED'"))
    amount = Column(Numeric(10, 2), nullable=False)
    status = Column(Enum("PENDING", "APPROVED", "REJECTED", "REFUNDED", name="payment_status"), nullable=False, server_default=text("'PENDING'"))
    transaction_reference = Column(String(120), nullable=True, unique=True)
    created_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"))
