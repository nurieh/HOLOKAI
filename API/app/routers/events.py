
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.schemas.event import (
    EventCreate,
    EventUpdate,
    EventResponse,
    EventRegistrationResponse,
    EventRegistrationStatus,
    EventPaymentStatus,
    EventResultCreate,
    EventResultUpdate,
    EventResultResponse,
    EventStatus,
    EventType
)
from app.core.dependencies import get_current_admin, get_current_user
from app.database.store import SQLStore
from app.database.connection import current_session
from app.models.entities import Event, EventRegistration, EventResult
from sqlalchemy import func, select


router = APIRouter(
    prefix="/events",
    tags=["Events"]
)


# ==========================================
# ALMACENAMIENTO TEMPORAL EN MEMORIA
# ==========================================

events = SQLStore(Event)
registrations = SQLStore(EventRegistration)
event_results = SQLStore(EventResult)


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def get_existing_event(event_id: int):
    event = events.get(event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evento no encontrado"
        )

    return event


# ==========================================
# GET - LISTAR EVENTOS
# ==========================================

@router.get("/", response_model=list[EventResponse])
def get_events(
    event_status: EventStatus | None = Query(default=None),
    event_type: EventType | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100)
):
    result = list(events.values())

    if event_status is not None:
        result = [
            event for event in result
            if event["status"] == event_status
        ]

    if event_type is not None:
        result = [
            event for event in result
            if event["event_type"] == event_type
        ]

    result.sort(key=lambda event: event["event_date"])

    return result[skip:skip + limit]


# ==========================================
# GET - CONSULTAR EVENTO POR ID
# ==========================================

@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: int):
    return get_existing_event(event_id)


# ==========================================
# POST - CREAR EVENTO (ADMIN)
# ==========================================

@router.post(
    "/",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED
)
def create_event(
    event_data: EventCreate,
    current_admin: dict = Depends(get_current_admin)
):

    event = event_data.model_dump()

    now = datetime.now()

    event.update({
        "status": EventStatus.DRAFT,
        "created_by": current_admin["id"],
        "created_at": now,
        "updated_at": now
    })

    events.add(event)

    return event


# ==========================================
# PUT - ACTUALIZAR EVENTO (ADMIN)
# ==========================================

@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    event_data: EventUpdate,
    current_admin: dict = Depends(get_current_admin)
):
    event = get_existing_event(event_id)

    if event["status"] in (
        EventStatus.CANCELLED,
        EventStatus.COMPLETED
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pueden modificar eventos cancelados o completados"
        )

    update_data = event_data.model_dump(exclude_unset=True)

    # Comprobar las fechas combinando los datos nuevos y existentes
    new_event_date = update_data.get(
        "event_date",
        event["event_date"]
    )

    new_end_date = update_data.get(
        "end_date",
        event["end_date"]
    )

    if new_end_date is not None and new_end_date <= new_event_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La fecha de finalización debe ser posterior a la fecha del evento"
        )

    for field, value in update_data.items():
        event[field] = value

    event["updated_at"] = datetime.now()

    return event


# ==========================================
# DELETE - CANCELAR EVENTO (ADMIN)
# ==========================================

@router.delete("/{event_id}")
def cancel_event(
    event_id: int,
    current_admin: dict = Depends(get_current_admin)
):
    event = get_existing_event(event_id)

    if event["status"] == EventStatus.CANCELLED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El evento ya está cancelado"
        )

    if event["status"] == EventStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se puede cancelar un evento completado"
        )

    event["status"] = EventStatus.CANCELLED
    event["updated_at"] = datetime.now()

    return {
        "message": "Evento cancelado correctamente",
        "event_id": event_id
    }


@router.post(
    "/{event_id}/registrations",
    response_model=EventRegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_for_event(
    event_id: int,
    current_user: dict = Depends(get_current_user),
):
    session = current_session()
    event = session.scalar(select(Event).where(Event.id == event_id).with_for_update())
    if event is None:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    if event.status not in (EventStatus.PUBLISHED, EventStatus.FULL):
        raise HTTPException(status_code=409, detail="El evento no admite inscripciones")

    existing = session.scalar(select(EventRegistration).where(
        EventRegistration.event_id == event_id,
        EventRegistration.user_id == current_user["id"],
    ).with_for_update())
    if existing is not None and existing.status != EventRegistrationStatus.CANCELLED:
        raise HTTPException(status_code=409, detail="Ya tienes una inscripción para este evento")

    confirmed_count = session.scalar(select(func.count(EventRegistration.id)).where(
        EventRegistration.event_id == event_id,
        EventRegistration.status == EventRegistrationStatus.CONFIRMED,
    ))
    registration_status = (
        EventRegistrationStatus.CONFIRMED
        if confirmed_count < event.max_participants
        else EventRegistrationStatus.WAITLIST
    )
    payment_status = (
        EventPaymentStatus.NOT_REQUIRED
        if event.entry_fee == 0
        else EventPaymentStatus.PENDING
    )
    if existing is None:
        registration = EventRegistration(
            event_id=event_id,
            user_id=current_user["id"],
            status=registration_status,
            payment_status=payment_status,
        )
        session.add(registration)
    else:
        existing.status = registration_status
        existing.payment_status = payment_status
        registration = existing
    event.status = EventStatus.FULL if confirmed_count >= event.max_participants else EventStatus.PUBLISHED
    session.flush()
    return registration


@router.get(
    "/{event_id}/registrations",
    response_model=list[EventRegistrationResponse],
)
def list_event_registrations(
    event_id: int,
    current_admin: dict = Depends(get_current_admin),
):
    get_existing_event(event_id)
    session = current_session()
    return session.scalars(
        select(EventRegistration)
        .where(EventRegistration.event_id == event_id)
        .order_by(EventRegistration.registration_date)
    ).all()


@router.delete("/{event_id}/registrations/me", status_code=status.HTTP_204_NO_CONTENT)
def cancel_my_registration(
    event_id: int,
    current_user: dict = Depends(get_current_user),
):
    session = current_session()
    event = session.scalar(select(Event).where(Event.id == event_id).with_for_update())
    if event is None:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    registration = session.scalar(select(EventRegistration).where(
        EventRegistration.event_id == event_id,
        EventRegistration.user_id == current_user["id"],
    ).with_for_update())
    if registration is None or registration.status == EventRegistrationStatus.CANCELLED:
        raise HTTPException(status_code=404, detail="No tienes una inscripción activa")

    was_confirmed = registration.status == EventRegistrationStatus.CONFIRMED
    registration.status = EventRegistrationStatus.CANCELLED
    if was_confirmed:
        waiting = session.scalars(select(EventRegistration).where(
            EventRegistration.event_id == event_id,
            EventRegistration.status == EventRegistrationStatus.WAITLIST,
        ).order_by(EventRegistration.registration_date).with_for_update()).first()
        if waiting is not None:
            waiting.status = EventRegistrationStatus.CONFIRMED

    active_count = session.scalar(select(func.count(EventRegistration.id)).where(
        EventRegistration.event_id == event_id,
        EventRegistration.status == EventRegistrationStatus.CONFIRMED,
    ))
    event.status = EventStatus.FULL if active_count >= event.max_participants else EventStatus.PUBLISHED
    return None


@router.get("/{event_id}/results", response_model=list[EventResultResponse])
def list_event_results(event_id: int):
    get_existing_event(event_id)
    return current_session().scalars(select(EventResult).where(
        EventResult.event_id == event_id
    ).order_by(EventResult.position)).all()


@router.post(
    "/{event_id}/results",
    response_model=EventResultResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_event_result(
    event_id: int,
    result_data: EventResultCreate,
    current_admin: dict = Depends(get_current_admin),
):
    get_existing_event(event_id)
    session = current_session()
    registration = session.scalar(select(EventRegistration).where(
        EventRegistration.event_id == event_id,
        EventRegistration.user_id == result_data.user_id,
    ))
    if registration is None or registration.status == EventRegistrationStatus.CANCELLED:
        raise HTTPException(status_code=404, detail="El usuario no tiene una inscripción válida en este evento")
    result = EventResult(event_id=event_id, **result_data.model_dump())
    session.add(result)
    session.flush()
    return result


@router.patch(
    "/{event_id}/results/{user_id}",
    response_model=EventResultResponse,
)
def update_event_result(
    event_id: int,
    user_id: int,
    result_data: EventResultUpdate,
    current_admin: dict = Depends(get_current_admin),
):
    result = current_session().scalar(select(EventResult).where(
        EventResult.event_id == event_id,
        EventResult.user_id == user_id,
    ))
    if result is None:
        raise HTTPException(status_code=404, detail="Resultado no encontrado")
    for field, value in result_data.model_dump(exclude_unset=True).items():
        setattr(result, field, value)
    return result
