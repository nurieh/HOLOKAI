from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.database.connection import engine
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
    coupons
)
from app.routers.stock_movements import router as stock_movements_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    engine.dispose()


app = FastAPI(
    title="HOLOKAI API",
    description="API REST para la plataforma HOLOKAI",
    version="1.0.0",
    lifespan=lifespan,
)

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
app.include_router(events.admin_results_router, prefix="/api/v1")
app.include_router(stock_movements_router, prefix="/api/v1")

@app.get("/")
def home():
    return {
        "message": "Bienvenido a HOLOKAI API",
        "status": "online"
    }


@app.get("/health")
def health():
    return {"status": "ok"}
