"""Idempotently insert a small HOLOKAI demo catalogue into existing MySQL tables.

Requires an active ADMIN first, because events and opening stock movements are
audited against that existing user. No tables are created or altered.
"""

from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.connection import SessionLocal
from app.models.category import Category
from app.models.event import Event
from app.models.product import Product
from app.models.product_image import ProductImage
from app.models.stock_movement import StockMovement
from app.models.user import User
from mysql_guard import mysql_named_lock


LOCK_NAME = "holokai:demo-data-seed"

CATEGORY_DATA = (
    ("Pokémon TCG", "Cartas y productos de demostración de Pokémon TCG."),
    ("Magic: The Gathering", "Productos de demostración de Magic: The Gathering."),
    ("Yu-Gi-Oh! TCG", "Productos de demostración de Yu-Gi-Oh! TCG."),
    ("One Piece Card Game", "Productos de demostración de One Piece Card Game."),
    ("Accesorios TCG", "Accesorios genéricos para juegos de cartas coleccionables."),
)

# Art URLs are real TCGdex Base Set card scans. Other generic demo products
# intentionally have no image rather than presenting unrelated/fabricated art.
PRODUCT_DATA = (
    ("HK-DEMO-PKM-001", "Pikachu · Base Set 58", "Pokémon TCG", "Carta individual de demostración; referencia Base Set 58.", "1.50", 20, "https://assets.tcgdex.net/en/base/base1/58/high.webp", True),
    ("HK-DEMO-PKM-002", "Charizard · Base Set 4", "Pokémon TCG", "Carta individual de demostración; referencia Base Set 4.", "95.00", 2, "https://assets.tcgdex.net/en/base/base1/4/high.webp", True),
    ("HK-DEMO-PKM-003", "Mewtwo · Base Set 10", "Pokémon TCG", "Carta individual de demostración; referencia Base Set 10.", "8.00", 8, None, False),
    ("HK-DEMO-PKM-004", "Sobre Pokémon TCG · unidad demo", "Pokémon TCG", "Sobre sellado de demostración; contenido no especificado.", "5.00", 24, None, False),
    ("HK-DEMO-MTG-005", "Caja de sobres Magic · demo", "Magic: The Gathering", "Caja de sobres de demostración; edición no especificada.", "119.99", 4, None, False),
    ("HK-DEMO-YGO-006", "Sobre Yu-Gi-Oh! TCG · unidad demo", "Yu-Gi-Oh! TCG", "Sobre sellado de demostración; edición no especificada.", "4.50", 18, None, False),
    ("HK-DEMO-OP-007", "Sobre One Piece Card Game · unidad demo", "One Piece Card Game", "Sobre sellado de demostración; edición no especificada.", "5.00", 16, None, False),
    ("HK-DEMO-ACC-008", "Fundas estándar · 100 unidades", "Accesorios TCG", "Fundas genéricas tamaño estándar para cartas TCG.", "8.50", 30, None, False),
    ("HK-DEMO-ACC-009", "Deck box estándar", "Accesorios TCG", "Caja genérica para guardar una baraja estándar.", "6.00", 15, None, False),
    ("HK-DEMO-ACC-010", "Set de dados contadores · 6 unidades", "Accesorios TCG", "Dados genéricos para contadores durante partidas.", "4.00", 22, None, False),
)

EVENT_DATA = (
    ("HOLOKAI Demo · Torneo Pokémon TCG", "Torneo de demostración para Pokémon TCG.", "Pokémon TCG", 16, "Premios de demostración para los primeros puestos."),
    ("HOLOKAI Demo · Torneo Magic: The Gathering", "Torneo de demostración para Magic: The Gathering.", "Magic: The Gathering", 12, "Premios de demostración para los primeros puestos."),
    ("HOLOKAI Demo · Torneo multijuego TCG", "Torneo de demostración para varios juegos de cartas.", "Varios juegos TCG", 24, "Actividad de demostración."),
)


def seed_demo_data(db: Session, admin_id: int | None) -> dict[str, int]:
    created = {"categories": 0, "products": 0, "images": 0, "stock_movements": 0, "events": 0, "events_pending_admin": 0}
    categories: dict[str, Category] = {}

    for name, description in CATEGORY_DATA:
        row = db.query(Category).filter(Category.name == name).first()
        if row is None:
            row = Category(name=name, description=description, is_active=True)
            db.add(row)
            db.flush()
            created["categories"] += 1
        elif not row.is_active:
            raise RuntimeError(f"La categoría existente '{name}' está inactiva; no se modificó.")
        categories[name] = row

    for sku, name, category_name, description, price, stock, image_url, featured in PRODUCT_DATA:
        product = db.query(Product).filter(Product.sku == sku).first()
        if product is not None:
            continue
        product = Product(
            category_id=categories[category_name].id,
            name=name,
            sku=sku,
            description=description,
            price=Decimal(price),
            stock=stock,
            status="ACTIVE",
            is_featured=featured,
            is_new=False,
        )
        db.add(product)
        db.flush()
        created["products"] += 1
        db.add(StockMovement(
            product_id=product.id,
            user_id=admin_id,
            movement_type="ENTRY",
            quantity=stock,
            previous_stock=0,
            new_stock=stock,
            reason="Carga inicial del catálogo de demostración HOLOKAI",
        ))
        created["stock_movements"] += 1
        if image_url:
            db.add(ProductImage(
                product_id=product.id,
                image_url=image_url,
                is_main=True,
                position=0,
            ))
            created["images"] += 1

    if admin_id is None:
        created["events_pending_admin"] = len(EVENT_DATA)
        db.flush()
        return created

    now = datetime.now().replace(microsecond=0)
    for offset, (title, description, game_name, capacity, prizes) in enumerate(EVENT_DATA, start=1):
        if db.query(Event.id).filter(Event.title == title).first() is not None:
            continue
        db.add(Event(
            title=title,
            description=description,
            event_type="TOURNAMENT",
            game_name=game_name,
            location="HOLOKAI · evento de demostración",
            event_date=now + timedelta(days=offset),
            max_participants=capacity,
            entry_fee=Decimal("0.00"),
            prize_description=prizes,
            status="PUBLISHED",
            created_by=admin_id,
        ))
        created["events"] += 1

    db.flush()
    return created


def main() -> int:
    try:
        with mysql_named_lock(LOCK_NAME):
            with SessionLocal.begin() as db:
                admin = db.query(User).filter(User.role == "ADMIN", User.status == "ACTIVE").order_by(User.id).first()
                created = seed_demo_data(db, admin.id if admin else None)
        print("Inicialización terminada. Registros nuevos:")
        for table, count in created.items():
            print(f"  {table}: {count}")
        print("Las filas existentes se conservaron; puedes ejecutar el comando de nuevo sin duplicar el catálogo demo.")
        if created["events_pending_admin"]:
            print(f"Pendiente crear administrador y volver a ejecutar el script para insertar {created['events_pending_admin']} torneos.")
        return 0
    except (IntegrityError, RuntimeError, OSError) as exc:
        print(f"No se pudo inicializar el catálogo: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
