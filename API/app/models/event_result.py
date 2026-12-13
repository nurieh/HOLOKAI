from sqlalchemy import BigInteger, Column, Enum, ForeignKey, ForeignKeyConstraint, Integer, Numeric, String, Text, TIMESTAMP, UniqueConstraint, text
from sqlalchemy.dialects import mysql

from app.database.connection import Base

UNSIGNED_BIGINT = BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql").with_variant(Integer, "sqlite")
UNSIGNED_INT = Integer().with_variant(mysql.INTEGER(unsigned=True), "mysql")


class EventRegistration(Base):
    __tablename__ = "event_registrations"
    __table_args__ = (UniqueConstraint("event_id", "user_id", name="uk_event_registrations_event_user"),)

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    event_id = Column(UNSIGNED_BIGINT, ForeignKey("events.id", onupdate="CASCADE", ondelete="CASCADE", name="fk_event_registrations_event_id"), nullable=False)
    user_id = Column(UNSIGNED_BIGINT, ForeignKey("users.id", onupdate="CASCADE", ondelete="CASCADE", name="fk_event_registrations_user_id"), nullable=False)
    registration_date = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"))
    status = Column(Enum("CONFIRMED", "WAITLIST", "CANCELLED", "ATTENDED", "NO_SHOW", name="event_registration_status"), nullable=False, server_default=text("'CONFIRMED'"))
    payment_status = Column(Enum("NOT_REQUIRED", "PENDING", "PAID", "REFUNDED", name="event_payment_status"), nullable=False, server_default=text("'NOT_REQUIRED'"))


class EventResult(Base):
    __tablename__ = "event_results"
    __table_args__ = (
        ForeignKeyConstraint(
            ["event_id", "user_id"],
            ["event_registrations.event_id", "event_registrations.user_id"],
            onupdate="CASCADE",
            ondelete="CASCADE",
            name="fk_event_results_registration",
        ),
    )

    id = Column(UNSIGNED_BIGINT, primary_key=True, autoincrement=True)
    event_id = Column(UNSIGNED_BIGINT, nullable=False)
    user_id = Column(UNSIGNED_BIGINT, nullable=False)
    position = Column(UNSIGNED_INT, nullable=False)
    points = Column(Numeric(8, 2), nullable=False)
    prize = Column(String(180), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, nullable=True, server_default=text("CURRENT_TIMESTAMP"))
