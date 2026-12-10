from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError

from app.database.connection import (
    bind_session,
    database_configured,
    get_session_factory,
    reset_session,
)
from app.routers import (
    products,
    categories,
    product_images,
    users,
    auth,
    orders,
    payments,
    addresses,
    events,
    carts,
    cart_items,
    favorites,
    coupons,
    inventory
)

app = FastAPI(
    title="HOLOKAI API",
    description="API REST para la plataforma HOLOKAI",
    version="1.0.0"
)


@app.middleware("http")
async def database_transaction(request: Request, call_next):
    """Una sesión y una transacción SQL por petición; los errores revierten cambios."""
    if not database_configured():
        if request.url.path.startswith("/api/"):
            return JSONResponse(
                status_code=503,
                content={"detail": "Configura DATABASE_URL o las variables DB_* para usar la API"},
            )
        return await call_next(request)

    factory = get_session_factory()
    session = factory()
    token = bind_session(session)
    try:
        response = await call_next(request)
        if response.status_code < 400:
            session.commit()
        else:
            session.rollback()
        return response
    except IntegrityError:
        session.rollback()
        return JSONResponse(status_code=409, content={"detail": "La operación entra en conflicto con una restricción de datos"})
    except OperationalError:
        session.rollback()
        return JSONResponse(status_code=503, content={"detail": "No se puede conectar con la base de datos"})
    except SQLAlchemyError:
        session.rollback()
        return JSONResponse(status_code=500, content={"detail": "Error al acceder a la base de datos"})
    finally:
        reset_session(token)
        session.close()


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    return JSONResponse(status_code=409, content={"detail": "La operación entra en conflicto con una restricción de datos"})


@app.exception_handler(OperationalError)
async def database_unavailable_handler(request: Request, exc: OperationalError):
    return JSONResponse(status_code=503, content={"detail": "No se puede conectar con la base de datos"})


@app.exception_handler(SQLAlchemyError)
async def database_error_handler(request: Request, exc: SQLAlchemyError):
    return JSONResponse(status_code=500, content={"detail": "Error al acceder a la base de datos"})

app.include_router(products.router, prefix="/api/v1")
app.include_router(categories.router, prefix="/api/v1")
app.include_router(product_images.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(orders.router, prefix="/api/v1")
app.include_router(payments.router, prefix="/api/v1")
app.include_router(addresses.router, prefix="/api/v1")
app.include_router(events.router, prefix="/api/v1")
app.include_router(carts.router, prefix="/api/v1")
app.include_router(cart_items.router, prefix="/api/v1")
app.include_router(favorites.router, prefix="/api/v1")
app.include_router(coupons.router, prefix="/api/v1")
app.include_router(inventory.router, prefix="/api/v1")

@app.get("/")
def home():
    return {
        "message": "Bienvenido a HOLOKAI API",
        "status": "online"
    }


@app.get("/health")
def health():
    return {"status": "ok"}
