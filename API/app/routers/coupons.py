from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_admin, get_current_user
from app.database.connection import get_db
from app.models.coupon import Coupon
from app.models.coupon_redemption import CouponRedemption
from app.schemas.coupon import (
    CouponCreate, CouponDiscountType, CouponResponse, CouponUpdate,
    CouponValidationRequest, CouponValidationResponse,
)

router = APIRouter(prefix="/coupons", tags=["Coupons"])


def normalize_code(code: str) -> str:
    return code.strip().upper()


def normalize_datetime(value: datetime | None):
    if value is not None and value.tzinfo is not None:
        return value.replace(tzinfo=None)
    return value


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="El cupón ya existe o infringe una restricción de la base de datos") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al guardar el cupón") from exc


def get_existing_coupon(db: Session, coupon_id: int) -> Coupon:
    coupon = db.get(Coupon, coupon_id)
    if coupon is None:
        raise HTTPException(status_code=404, detail="Cupón no encontrado")
    return coupon


def validate_coupon_rules(coupon: Coupon, user_id: int, purchase_amount: Decimal, db: Session) -> Decimal:
    now = datetime.now()
    start_date = normalize_datetime(coupon.start_date)
    end_date = normalize_datetime(coupon.end_date)
    if not coupon.is_active:
        raise HTTPException(status_code=400, detail="Este cupón no está activo")
    if start_date is not None and now < start_date:
        raise HTTPException(status_code=400, detail="Este cupón todavía no está disponible")
    if end_date is not None and now > end_date:
        raise HTTPException(status_code=400, detail="Este cupón ha caducado")
    if coupon.max_uses is not None and coupon.used_count >= coupon.max_uses:
        raise HTTPException(status_code=400, detail="Este cupón ha alcanzado su límite de usos")
    if purchase_amount < coupon.min_purchase:
        raise HTTPException(status_code=400, detail=f"La compra mínima para este cupón es de {coupon.min_purchase} €")
    if db.query(CouponRedemption.id).filter_by(coupon_id=coupon.id, user_id=user_id).first():
        raise HTTPException(status_code=400, detail="Ya has utilizado este cupón anteriormente")

    if coupon.discount_type == CouponDiscountType.PERCENTAGE.value:
        discount = purchase_amount * coupon.discount_value / Decimal("100")
    else:
        discount = coupon.discount_value
    return min(discount, purchase_amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def register_coupon_redemption(
    db: Session,
    coupon: Coupon,
    user_id: int,
    order_id: int,
    discount: Decimal,
) -> CouponRedemption:
    if db.query(CouponRedemption.id).filter_by(order_id=order_id).first():
        raise HTTPException(status_code=400, detail="Este pedido ya tiene un cupón aplicado")
    redemption = CouponRedemption(
        coupon_id=coupon.id,
        user_id=user_id,
        order_id=order_id,
        discount_applied=discount,
    )
    coupon.used_count += 1
    db.add(redemption)
    return redemption


@router.post("/", response_model=CouponResponse, status_code=status.HTTP_201_CREATED)
def create_coupon(
    coupon_data: CouponCreate,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    code = normalize_code(coupon_data.code)
    start_date = normalize_datetime(coupon_data.start_date)
    end_date = normalize_datetime(coupon_data.end_date)
    if coupon_data.discount_type == CouponDiscountType.PERCENTAGE and coupon_data.discount_value > 100:
        raise HTTPException(status_code=400, detail="El descuento porcentual no puede superar el 100%")
    if start_date is not None and end_date is not None and start_date >= end_date:
        raise HTTPException(status_code=400, detail="La fecha de inicio debe ser anterior a la fecha de finalización")
    values = coupon_data.model_dump()
    values.update(code=code, discount_type=coupon_data.discount_type.value, start_date=start_date, end_date=end_date, used_count=0)
    row = Coupon(**values)
    db.add(row)
    _commit(db)
    db.refresh(row)
    return row


@router.get("/", response_model=list[CouponResponse])
def get_coupons(
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    return db.query(Coupon).order_by(Coupon.created_at.desc(), Coupon.id.desc()).all()


@router.get("/{coupon_id}", response_model=CouponResponse)
def get_coupon(
    coupon_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    return get_existing_coupon(db, coupon_id)


@router.put("/{coupon_id}", response_model=CouponResponse)
def update_coupon(
    coupon_data: CouponUpdate,
    coupon_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    row = get_existing_coupon(db, coupon_id)
    changes = coupon_data.model_dump(exclude_unset=True)
    for key in ("code", "discount_type", "discount_value", "min_purchase", "is_active"):
        if key in changes and changes[key] is None:
            raise HTTPException(status_code=400, detail=f"El campo '{key}' no puede ser null")
    if changes.get("code") is not None:
        changes["code"] = normalize_code(changes["code"])
    for key in ("start_date", "end_date"):
        if key in changes:
            changes[key] = normalize_datetime(changes[key])
    discount_type = changes.get("discount_type", row.discount_type)
    if hasattr(discount_type, "value"):
        discount_type = discount_type.value
    discount_value = changes.get("discount_value", row.discount_value)
    if discount_type == CouponDiscountType.PERCENTAGE.value and discount_value > 100:
        raise HTTPException(status_code=400, detail="El descuento porcentual no puede superar el 100%")
    start_date = changes.get("start_date", row.start_date)
    end_date = changes.get("end_date", row.end_date)
    if start_date is not None and end_date is not None and start_date >= end_date:
        raise HTTPException(status_code=400, detail="La fecha de inicio debe ser anterior a la fecha de finalización")
    max_uses = changes.get("max_uses", row.max_uses)
    if max_uses is not None and max_uses < row.used_count:
        raise HTTPException(status_code=400, detail="El límite de usos no puede ser inferior a los usos actuales")
    for field, value in changes.items():
        setattr(row, field, value.value if hasattr(value, "value") else value)
    _commit(db)
    db.refresh(row)
    return row


@router.delete("/{coupon_id}")
def deactivate_coupon(
    coupon_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    row = get_existing_coupon(db, coupon_id)
    row.is_active = False
    _commit(db)
    return {"message": "Cupón desactivado correctamente", "coupon_id": coupon_id}


@router.post("/validate", response_model=CouponValidationResponse)
def validate_coupon_endpoint(
    validation_data: CouponValidationRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    coupon = db.query(Coupon).filter(Coupon.code == normalize_code(validation_data.code)).first()
    if coupon is None:
        raise HTTPException(status_code=404, detail="El código de cupón no existe")
    discount = validate_coupon_rules(coupon, current_user["id"], validation_data.purchase_amount, db)
    return {"valid": True, "message": "Cupón válido", "coupon_id": coupon.id, "discount": discount}