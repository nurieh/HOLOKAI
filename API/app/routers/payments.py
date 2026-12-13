from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_admin, get_current_user
from app.database.connection import get_db
from app.models.order import Order
from app.models.payment import Payment
from app.schemas.order import OrderStatus
from app.schemas.payment import PaymentCreate, PaymentResponse, PaymentStatus, PaymentUpdate
from app.schemas.user import UserRole

router = APIRouter(prefix="/payments", tags=["Payments"])


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="El pago infringe una restricción de datos") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al guardar el pago") from exc


def get_existing_payment(db: Session, payment_id: int) -> Payment:
    row = db.get(Payment, payment_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Pago no encontrado")
    return row


def get_existing_order(db: Session, order_id: int) -> Order:
    row = db.get(Order, order_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return row


def check_payment_owner(db: Session, payment: Payment, user: dict) -> Payment:
    order = get_existing_order(db, payment.order_id)
    if user["role"] != UserRole.ADMIN and order.user_id != user["id"]:
        raise HTTPException(status_code=403, detail="No tienes permiso para consultar este pago")
    return payment


def generate_transaction_reference() -> str:
    return f"HK-PAY-{uuid4().hex[:16].upper()}"


@router.get("/", response_model=list[PaymentResponse])
def get_payments(
    payment_status: PaymentStatus | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    query = db.query(Payment).join(Order, Payment.order_id == Order.id)
    if current_user["role"] != UserRole.ADMIN:
        query = query.filter(Order.user_id == current_user["id"])
    if payment_status is not None:
        query = query.filter(Payment.status == payment_status.value)
    return query.order_by(Payment.created_at.desc(), Payment.id.desc()).offset(skip).limit(limit).all()


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    return check_payment_owner(db, get_existing_payment(db, payment_id), current_user)


@router.post("/", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def create_payment(
    payment_data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    order = get_existing_order(db, payment_data.order_id)
    if current_user["role"] != UserRole.ADMIN and order.user_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="No puedes realizar pagos de pedidos de otros usuarios")
    if order.status != OrderStatus.PENDING.value:
        raise HTTPException(status_code=400, detail="El pedido no está pendiente de pago")
    duplicate = db.query(Payment.id).filter(
        Payment.order_id == order.id,
        Payment.status.in_([PaymentStatus.PENDING.value, PaymentStatus.APPROVED.value]),
    ).first()
    if duplicate:
        raise HTTPException(status_code=400, detail="Este pedido ya tiene un pago pendiente o aprobado")
    payment = Payment(
        order_id=order.id,
        payment_method=payment_data.payment_method.value,
        amount=order.total,
        status=PaymentStatus.PENDING.value,
        transaction_reference=generate_transaction_reference(),
    )
    db.add(payment)
    _commit(db)
    db.refresh(payment)
    return payment


@router.put("/{payment_id}", response_model=PaymentResponse)
def update_payment(
    payment_id: int,
    payment_data: PaymentUpdate,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    payment = get_existing_payment(db, payment_id)
    order = get_existing_order(db, payment.order_id)
    current = PaymentStatus(payment.status)
    new_status = payment_data.status
    if current == new_status:
        return payment
    allowed = {
        PaymentStatus.PENDING: (PaymentStatus.APPROVED, PaymentStatus.REJECTED),
        PaymentStatus.APPROVED: (PaymentStatus.REFUNDED,),
    }.get(current, ())
    if new_status not in allowed:
        raise HTTPException(status_code=400, detail=f"No se puede cambiar el pago de {current.value} a {new_status.value}")
    if new_status == PaymentStatus.APPROVED and order.status != OrderStatus.PENDING.value:
        raise HTTPException(status_code=400, detail="El pedido ya no está pendiente")
    payment.status = new_status.value
    if new_status == PaymentStatus.APPROVED:
        order.status = OrderStatus.CONFIRMED.value
    _commit(db)
    db.refresh(payment)
    return payment