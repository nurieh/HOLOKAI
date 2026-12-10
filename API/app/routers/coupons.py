
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select

from app.schemas.coupon import (
    CouponCreate,
    CouponUpdate,
    CouponResponse,
    CouponDiscountType,
    CouponValidationRequest,
    CouponValidationResponse,
)
from app.core.dependencies import get_current_user, get_current_admin
from app.database.store import SQLStore
from app.models.entities import Coupon, CouponRedemption
from app.database.connection import current_session


router = APIRouter(
    prefix="/coupons",
    tags=["Coupons"]
)


# Persistencia SQL
coupons = SQLStore(Coupon)
coupon_redemptions = SQLStore(CouponRedemption)



def register_coupon_redemption(
    coupon_id: int,
    user_id: int,
    order_id: int,
    discount: Decimal
):

    coupon = coupons.get(coupon_id)

    if coupon is None:
        raise HTTPException(404, "Cupón no encontrado")

    # Evitar que un usuario canjee dos veces el mismo cupón.
    for redemption in coupon_redemptions.values():
        if (
            redemption["coupon_id"] == coupon_id
            and redemption["user_id"] == user_id
        ):
            raise HTTPException(
                400,
                "Este usuario ya ha utilizado este cupón"
            )

    # Evitar que un pedido tenga más de un canje.
    for redemption in coupon_redemptions.values():
        if redemption["order_id"] == order_id:
            raise HTTPException(
                400,
                "Este pedido ya tiene un cupón aplicado"
            )

    redemption = {
        "coupon_id": coupon_id,
        "user_id": user_id,
        "order_id": order_id,
        "discount_applied": discount,
        "redeemed_at": datetime.now()
    }

    coupon_redemptions.add(redemption)

    coupon["used_count"] += 1

    return redemption


def normalize_code(code: str) -> str:
    return code.strip().upper()

def normalize_datetime(value: datetime | None):
    if value is None:
        return None

    if value.tzinfo is not None:
        return value.replace(tzinfo=None)

    return value

def get_existing_coupon(coupon_id: int):
    coupon = coupons.get(coupon_id)

    if coupon is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cupón no encontrado"
        )

    return coupon


def validate_coupon_rules(coupon: dict, user_id: int, purchase_amount: Decimal):
    current_session().scalar(
        select(Coupon).where(Coupon.id == coupon["id"]).with_for_update()
    )
    now = datetime.now()

    start_date = normalize_datetime(coupon["start_date"])
    end_date = normalize_datetime(coupon["end_date"])

    if not coupon["is_active"]:
        raise HTTPException(400, "Este cupón no está activo")

    if start_date is not None and now < start_date:
        raise HTTPException(400, "Este cupón todavía no está disponible")

    if end_date is not None and now > end_date:
        raise HTTPException(400, "Este cupón ha caducado")

    if (
        coupon["max_uses"] is not None
        and coupon["used_count"] >= coupon["max_uses"]
    ):
        raise HTTPException(400, "Este cupón ha alcanzado su límite de usos")

    if purchase_amount < coupon["min_purchase"]:
        raise HTTPException(
            400,
            f"La compra mínima para este cupón es de {coupon['min_purchase']} €"
        )

    for redemption in coupon_redemptions.values():
        if (
            redemption["coupon_id"] == coupon["id"]
            and redemption["user_id"] == user_id
        ):
            raise HTTPException(
                400,
                "Ya has utilizado este cupón anteriormente"
            )

    if coupon["discount_type"] == CouponDiscountType.PERCENTAGE:
        discount = (
            purchase_amount * coupon["discount_value"] / Decimal("100")
        )
    else:
        discount = coupon["discount_value"]

    # El descuento nunca puede superar el importe de la compra.
    discount = min(discount, purchase_amount)

    return discount.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


@router.post(
    "/",
    response_model=CouponResponse,
    status_code=status.HTTP_201_CREATED
)
def create_coupon(
    coupon_data: CouponCreate,
    current_admin=Depends(get_current_admin)
):

    code = normalize_code(coupon_data.code)

    start_date = normalize_datetime(coupon_data.start_date)
    end_date = normalize_datetime(coupon_data.end_date)

    if any(coupon["code"] == code for coupon in coupons.values()):
        raise HTTPException(
            status_code=409,
            detail="Ya existe un cupón con ese código"
        )

    if (
        coupon_data.discount_type == CouponDiscountType.PERCENTAGE
        and coupon_data.discount_value > 100
    ):
        raise HTTPException(
            status_code=400,
            detail="El descuento porcentual no puede superar el 100%"
        )

    if (
            start_date is not None
            and end_date is not None
            and start_date >= end_date
    ):
        raise HTTPException(
            status_code=400,
            detail="La fecha de inicio debe ser anterior a la fecha de finalización"
        )

    new_coupon = {
        **coupon_data.model_dump(),
        "start_date": start_date,
        "end_date": end_date,
        "code": code,
        "used_count": 0,
        "created_at": datetime.now()
    }

    coupons.add(new_coupon)

    return new_coupon


@router.get(
    "/",
    response_model=list[CouponResponse]
)
def get_coupons(
    current_admin=Depends(get_current_admin)
):
    return sorted(
        coupons.values(),
        key=lambda coupon: coupon["created_at"],
        reverse=True
    )


@router.get(
    "/{coupon_id}",
    response_model=CouponResponse
)
def get_coupon(
    coupon_id: int = Path(gt=0),
    current_admin=Depends(get_current_admin)
):
    return get_existing_coupon(coupon_id)


@router.put(
    "/{coupon_id}",
    response_model=CouponResponse
)
def update_coupon(
    coupon_data: CouponUpdate,
    coupon_id: int = Path(gt=0),
    current_admin=Depends(get_current_admin)
):
    coupon = get_existing_coupon(coupon_id)

    update_data = coupon_data.model_dump(exclude_unset=True)

    if "start_date" in update_data:
        update_data["start_date"] = normalize_datetime(update_data["start_date"])

    if "end_date" in update_data:
        update_data["end_date"] = normalize_datetime(update_data["end_date"])

    if "code" in update_data and update_data["code"] is not None:
        update_data["code"] = normalize_code(update_data["code"])

        for existing in coupons.values():
            if (
                existing["id"] != coupon_id
                and existing["code"] == update_data["code"]
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Ya existe un cupón con ese código"
                )

    discount_type = update_data.get(
        "discount_type",
        coupon["discount_type"]
    )

    discount_value = update_data.get(
        "discount_value",
        coupon["discount_value"]
    )

    if (
        discount_type == CouponDiscountType.PERCENTAGE
        and discount_value > 100
    ):
        raise HTTPException(
            status_code=400,
            detail="El descuento porcentual no puede superar el 100%"
        )

    start_date = update_data.get("start_date", coupon["start_date"])
    end_date = update_data.get("end_date", coupon["end_date"])

    if (
        start_date is not None
        and end_date is not None
        and start_date >= end_date
    ):
        raise HTTPException(
            status_code=400,
            detail="La fecha de inicio debe ser anterior a la fecha de finalización"
        )

    max_uses = update_data.get("max_uses", coupon["max_uses"])

    if (
        max_uses is not None
        and max_uses < coupon["used_count"]
    ):
        raise HTTPException(
            status_code=400,
            detail="El límite de usos no puede ser inferior a los usos actuales"
        )

    coupon.update(update_data)

    return coupon


@router.delete("/{coupon_id}")
def deactivate_coupon(
    coupon_id: int = Path(gt=0),
    current_admin=Depends(get_current_admin)
):
    coupon = get_existing_coupon(coupon_id)

    coupon["is_active"] = False

    return {
        "message": "Cupón desactivado correctamente",
        "coupon_id": coupon_id
    }


@router.post(
    "/validate",
    response_model=CouponValidationResponse
)
def validate_coupon_endpoint(
    validation_data: CouponValidationRequest,
    current_user=Depends(get_current_user)
):
    code = normalize_code(validation_data.code)

    coupon = next(
        (
            coupon for coupon in coupons.values()
            if coupon["code"] == code
        ),
        None
    )

    if coupon is None:
        raise HTTPException(
            status_code=404,
            detail="El código de cupón no existe"
        )

    discount = validate_coupon_rules(
        coupon,
        current_user["id"],
        validation_data.purchase_amount
    )

    return {
        "valid": True,
        "message": "Cupón válido",
        "coupon_id": coupon["id"],
        "discount": discount
    }
