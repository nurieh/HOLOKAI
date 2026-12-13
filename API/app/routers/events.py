from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_admin, get_current_user
from app.database.connection import get_db
from app.models.event import Event
from app.models.event_result import EventRegistration, EventResult
from app.schemas.event import EventCreate, EventResponse, EventStatus, EventType, EventUpdate
from app.schemas.event_result import (
    EventRegistrationResponse,
    EventResultCreate,
    EventResultResponse,
    EventResultUpdate,
)
from app.schemas.user import UserRole

router = APIRouter(prefix="/events", tags=["Events"])
admin_results_router = APIRouter(prefix="/admin/events", tags=["Event Results"])


def _commit(db: Session, *, invalid_creator: bool = False) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        detail = (
            "El usuario creador no existe en la base de datos"
            if invalid_creator
            else "Los datos del evento infringen una restricción de la base de datos"
        )
        raise HTTPException(status_code=400, detail=detail) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error al guardar el evento") from exc


def get_existing_event(db: Session, event_id: int) -> Event:
    row = db.get(Event, event_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    return row


@router.get("/", response_model=list[EventResponse])
def get_events(
    event_status: EventStatus | None = Query(default=None),
    event_type: EventType | None = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Event)
    if event_status is not None:
        query = query.filter(Event.status == event_status.value)
    if event_type is not None:
        query = query.filter(Event.event_type == event_type.value)
    return query.order_by(Event.event_date, Event.id).offset(skip).limit(limit).all()


@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: int, db: Session = Depends(get_db)):
    return get_existing_event(db, event_id)


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    values = event_data.model_dump()
    values["event_type"] = event_data.event_type.value
    values.update(status=EventStatus.DRAFT.value, created_by=current_admin["id"])
    row = Event(**values)
    db.add(row)
    _commit(db, invalid_creator=True)
    db.refresh(row)
    return row


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    row = get_existing_event(db, event_id)
    if row.status in (EventStatus.CANCELLED.value, EventStatus.COMPLETED.value):
        raise HTTPException(status_code=400, detail="No se pueden modificar eventos cancelados o completados")
    changes = event_data.model_dump(exclude_unset=True)
    event_date = changes.get("event_date", row.event_date)
    end_date = changes.get("end_date", row.end_date)
    if end_date is not None and end_date <= event_date:
        raise HTTPException(status_code=400, detail="La fecha de finalización debe ser posterior a la fecha del evento")
    for field, value in changes.items():
        setattr(row, field, value.value if isinstance(value, (EventStatus, EventType)) else value)
    _commit(db)
    db.refresh(row)
    return row


@router.delete("/{event_id}")
def cancel_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    row = get_existing_event(db, event_id)
    if row.status == EventStatus.CANCELLED.value:
        raise HTTPException(status_code=400, detail="El evento ya está cancelado")
    if row.status == EventStatus.COMPLETED.value:
        raise HTTPException(status_code=400, detail="No se puede cancelar un evento completado")
    row.status = EventStatus.CANCELLED.value
    _commit(db)
    return {"message": "Evento cancelado correctamente", "event_id": event_id}


@router.post("/{event_id}/registrations", response_model=EventRegistrationResponse, status_code=status.HTTP_201_CREATED)
def register_for_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    event = db.query(Event).filter(Event.id == event_id).with_for_update().first()
    if event is None:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    if event.status not in (EventStatus.PUBLISHED.value, EventStatus.FULL.value):
        raise HTTPException(status_code=400, detail="El evento no admite inscripciones")

    registration = db.query(EventRegistration).filter_by(event_id=event_id, user_id=current_user["id"]).first()
    if registration is not None and registration.status != "CANCELLED":
        raise HTTPException(status_code=409, detail="Ya existe una inscripción para este evento")
    occupied = db.query(func.count(EventRegistration.id)).filter(
        EventRegistration.event_id == event_id,
        EventRegistration.status.in_(["CONFIRMED", "ATTENDED", "NO_SHOW"]),
    ).scalar() or 0
    confirmed = occupied < event.max_participants
    new_status = "CONFIRMED" if confirmed else "WAITLIST"
    payment_status = "PENDING" if event.entry_fee > 0 else "NOT_REQUIRED"
    if registration is None:
        registration = EventRegistration(
            event_id=event_id,
            user_id=current_user["id"],
            status=new_status,
            payment_status=payment_status,
        )
        db.add(registration)
    else:
        registration.status = new_status
        registration.payment_status = payment_status
    event.status = EventStatus.FULL.value if confirmed and occupied + 1 >= event.max_participants else EventStatus.PUBLISHED.value
    _commit(db)
    db.refresh(registration)
    return registration


@router.get("/{event_id}/registrations", response_model=list[EventRegistrationResponse])
def get_event_registrations(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    if db.get(Event, event_id) is None:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    query = db.query(EventRegistration).filter(EventRegistration.event_id == event_id)
    if current_user["role"] != UserRole.ADMIN:
        query = query.filter(EventRegistration.user_id == current_user["id"])
    return query.order_by(EventRegistration.registration_date, EventRegistration.id).all()


@router.delete("/{event_id}/registrations/me")
def cancel_my_event_registration(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    event = db.query(Event).filter(Event.id == event_id).with_for_update().first()
    if event is None:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    registration = db.query(EventRegistration).filter_by(event_id=event_id, user_id=current_user["id"]).with_for_update().first()
    if registration is None or registration.status == "CANCELLED":
        raise HTTPException(status_code=404, detail="No existe una inscripción activa para este evento")
    was_confirmed = registration.status in ("CONFIRMED", "ATTENDED")
    registration.status = "CANCELLED"
    if was_confirmed and event.status in (EventStatus.PUBLISHED.value, EventStatus.FULL.value):
        waiting = db.query(EventRegistration).filter_by(event_id=event_id, status="WAITLIST").order_by(EventRegistration.registration_date, EventRegistration.id).with_for_update().first()
        if waiting is not None:
            waiting.status = "CONFIRMED"
        confirmed_count = db.query(func.count(EventRegistration.id)).filter(
            EventRegistration.event_id == event_id,
            EventRegistration.status.in_(["CONFIRMED", "ATTENDED", "NO_SHOW"]),
        ).scalar() or 0
        event.status = EventStatus.FULL.value if confirmed_count >= event.max_participants else EventStatus.PUBLISHED.value
    _commit(db)
    return {"message": "Inscripción cancelada correctamente", "event_id": event_id}


@router.get("/{event_id}/results", response_model=list[EventResultResponse])
def get_event_results(event_id: int, db: Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    if event.status != EventStatus.COMPLETED.value:
        raise HTTPException(status_code=404, detail="Los resultados todavía no están publicados")
    return db.query(EventResult).filter_by(event_id=event_id).order_by(EventResult.position, EventResult.id).all()


@admin_results_router.post("/{event_id}/results", response_model=EventResultResponse, status_code=status.HTTP_201_CREATED)
def create_event_result(
    event_id: int,
    result_data: EventResultCreate,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    event = db.query(Event).filter(Event.id == event_id).with_for_update().first()
    if event is None:
        raise HTTPException(status_code=404, detail="Evento no encontrado")
    if event.status != EventStatus.COMPLETED.value:
        raise HTTPException(status_code=400, detail="Marca el evento como completado antes de publicar resultados")
    registration = db.query(EventRegistration).filter_by(event_id=event_id, user_id=result_data.user_id).first()
    if registration is None or registration.status in ("CANCELLED", "WAITLIST"):
        raise HTTPException(status_code=400, detail="El usuario no es un participante válido de este evento")
    if db.query(EventResult.id).filter_by(event_id=event_id, user_id=result_data.user_id).first():
        raise HTTPException(status_code=409, detail="El participante ya tiene un resultado para este evento")
    row = EventResult(event_id=event_id, **result_data.model_dump())
    db.add(row)
    _commit(db)
    db.refresh(row)
    return row


@admin_results_router.patch("/{event_id}/results/{result_id}", response_model=EventResultResponse)
def update_event_result(
    event_id: int,
    result_id: int,
    result_data: EventResultUpdate,
    db: Session = Depends(get_db),
    current_admin: dict = Depends(get_current_admin),
):
    row = db.query(EventResult).filter_by(id=result_id, event_id=event_id).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Resultado no encontrado")
    changes = result_data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="No se han enviado campos para actualizar")
    for field, value in changes.items():
        setattr(row, field, value)
    _commit(db)
    db.refresh(row)
    return row
