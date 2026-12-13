"""Idempotently seed the isolated HOLOKAI demo store.

The CLI refuses every database except the dedicated holokai_test database.
The reusable seed_demo_data() function is exercised against in-memory SQLite
by the automated tests and does not create schema or connect to MySQL.
"""

from __future__ import annotations

import secrets
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session


LOCK_NAME = "holokai:test-demo-seed"

CATEGORY_DATA = (
    ("Pokémon TCG", "Cartas, sobres y cajas selladas de Pokémon TCG."),
    ("Magic: The Gathering", "Mazos y sobres para partidas de Magic: The Gathering."),
    ("Yu-Gi-Oh! TCG", "Sobres, mazos y productos de Yu-Gi-Oh! TCG."),
    ("One Piece Card Game", "Mazos y sobres coleccionables de One Piece Card Game."),
    ("Disney Lorcana", "Productos de inicio y sobres coleccionables de Disney Lorcana."),
    ("Accesorios TCG", "Fundas, carpetas, cajas y accesorios para proteger cartas."),
)

# Las dos imágenes existentes son cartas concretas con arte correspondiente.
# Los demás productos no reciben una URL inventada ni una imagen ajena.
PRODUCT_DATA = (
    ("HK-DEMO-PKM-001", "Pikachu · Base Set 58", "Pokémon TCG", "Carta individual de demostración; referencia Base Set 58.", "1.50", 20, "https://assets.tcgdex.net/en/base/base1/58/high.webp", True),
    ("HK-DEMO-PKM-002", "Charizard · Base Set 4", "Pokémon TCG", "Carta individual de demostración; referencia Base Set 4.", "95.00", 2, "https://assets.tcgdex.net/en/base/base1/4/high.webp", True),
    ("HK-DEMO-PKM-003", "Mewtwo · Base Set 10", "Pokémon TCG", "Carta individual de demostración; referencia Base Set 10.", "8.00", 8, None, False),
    ("HK-DEMO-PKM-004", "Sobre Pokémon TCG · unidad demo", "Pokémon TCG", "Sobre sellado de demostración; edición no especificada.", "5.00", 24, None, False),
    ("HK-DEMO-MTG-005", "Caja de sobres Magic · demo", "Magic: The Gathering", "Caja de sobres de demostración; edición no especificada.", "119.99", 4, None, False),
    ("HK-DEMO-YGO-006", "Sobre Yu-Gi-Oh! TCG · unidad demo", "Yu-Gi-Oh! TCG", "Sobre sellado de demostración; edición no especificada.", "4.50", 18, None, False),
    ("HK-DEMO-OP-007", "Sobre One Piece Card Game · unidad demo", "One Piece Card Game", "Sobre sellado de demostración; edición no especificada.", "5.00", 16, None, False),
    ("HK-DEMO-ACC-008", "Fundas estándar · 100 unidades", "Accesorios TCG", "Fundas genéricas de tamaño estándar para cartas TCG.", "8.50", 30, None, False),
    ("HK-DEMO-ACC-009", "Deck box estándar", "Accesorios TCG", "Caja rígida genérica para guardar una baraja estándar.", "6.00", 15, None, False),
    ("HK-DEMO-ACC-010", "Set de dados contadores · 6 unidades", "Accesorios TCG", "Seis dados para contadores durante partidas y torneos.", "4.00", 22, None, False),
    ("HK-DEMO-PKM-011", "Booster Box Escarlata y Púrpura", "Pokémon TCG", "Caja de sobres para ampliar una colección de Pokémon TCG.", "139.90", 8, None, True),
    ("HK-DEMO-PKM-012", "ETB Pokémon 151", "Pokémon TCG", "Caja de entrenador con accesorios y sobres de colección.", "54.90", 7, None, True),
    ("HK-DEMO-PKM-013", "Colección especial Mew VMAX", "Pokémon TCG", "Colección de exhibición con carta promocional y sobres.", "39.90", 5, None, False),
    ("HK-DEMO-PKM-014", "Carpeta Pokémon · 9 bolsillos", "Accesorios TCG", "Carpeta de sobremesa para organizar cartas de una colección.", "19.90", 12, None, False),
    ("HK-DEMO-MTG-015", "Mazo Commander · Valle de Bloomburrow", "Magic: The Gathering", "Mazo de Commander listo para jugar con temática de Bloomburrow.", "44.90", 6, None, True),
    ("HK-DEMO-MTG-016", "Sobre Draft · Innistrad Remastered", "Magic: The Gathering", "Sobre de draft para partidas limitadas y colección.", "6.90", 20, None, False),
    ("HK-DEMO-MTG-017", "Bundle Magic Foundations", "Magic: The Gathering", "Bundle de iniciación con sobres y accesorios de juego.", "49.90", 5, None, False),
    ("HK-DEMO-YGO-018", "Structure Deck · Crimson King", "Yu-Gi-Oh! TCG", "Mazo estructurado para empezar a jugar o ampliar una estrategia.", "12.90", 9, None, False),
    ("HK-DEMO-YGO-019", "Sobre · Phantom Nightmare", "Yu-Gi-Oh! TCG", "Sobre de expansión para colección y construcción de mazos.", "4.50", 23, None, False),
    ("HK-DEMO-YGO-020", "Caja de sobres · Duelist Nexus", "Yu-Gi-Oh! TCG", "Caja de expansión en formato de sobres individuales.", "79.90", 4, None, True),
    ("HK-DEMO-OP-021", "Starter Deck · Uta", "One Piece Card Game", "Mazo inicial temático preparado para jugar.", "14.90", 10, None, False),
    ("HK-DEMO-OP-022", "Sobre OP-07 · 500 Years in the Future", "One Piece Card Game", "Sobre de expansión para ampliar mazos y colección.", "5.50", 26, None, False),
    ("HK-DEMO-OP-023", "Starter Deck · Whitebeard Pirates", "One Piece Card Game", "Mazo de inicio con estrategia centrada en los Piratas de Barbablanca.", "14.90", 8, None, False),
    ("HK-DEMO-LOR-024", "Starter Deck · Into the Inklands", "Disney Lorcana", "Mazo de inicio para aprender las reglas y jugar partidas casuales.", "17.90", 8, None, True),
    ("HK-DEMO-LOR-025", "Sobre · Ursula's Return", "Disney Lorcana", "Sobre de expansión para colección y construcción de mazos.", "5.90", 24, None, False),
    ("HK-DEMO-LOR-026", "Gift Set · The First Chapter", "Disney Lorcana", "Set de colección con sobres y contenido de inicio.", "34.90", 4, None, False),
    ("HK-DEMO-ACC-027", "Carpeta TCG · 12 bolsillos", "Accesorios TCG", "Carpeta de gran capacidad con bolsillos para cartas estándar.", "24.90", 9, None, False),
    ("HK-DEMO-ACC-028", "Deck box premium · cierre magnético", "Accesorios TCG", "Caja acolchada con cierre magnético para proteger una baraja.", "16.90", 11, None, False),
    ("HK-DEMO-ACC-029", "Fundas mate · 100 unidades", "Accesorios TCG", "Fundas mate tamaño estándar para barajas de juego frecuente.", "10.90", 18, None, False),
)

# (título, descripción, juego, días desde hoy, plazas, premios)
EVENT_DATA = (
    ("HOLOKAI Demo · Torneo Pokémon TCG", "Rondas suizas y final al mejor de tres para jugadores de Pokémon TCG.", "Pokémon TCG", 7, 16, "Vales de tienda para los tres primeros puestos."),
    ("HOLOKAI Demo · Torneo Magic: The Gathering", "Torneo Commander casual con inscripción gratuita y rondas abiertas.", "Magic: The Gathering", 14, 12, "Accesorios TCG para la clasificación final."),
    ("HOLOKAI Demo · Torneo multijuego TCG", "Encuentro de tienda con mesas para varios juegos de cartas.", "Varios juegos TCG", 21, 24, "Lote de sobres para el podio."),
    ("HOLOKAI Demo · Lorcana en Inklands", "Jornada de Disney Lorcana con rondas suizas y premios de participación.", "Disney Lorcana", -24, 16, "Mazos de inicio y sobres para el podio."),
    ("HOLOKAI Demo · One Piece Card Game OP-06", "Torneo de tienda de One Piece Card Game con clasificación final.", "One Piece Card Game", -45, 16, "Accesorios y sobres para los primeros puestos."),
)

ORDER_DATA = (
    (0, 40, "DELIVERED", (("HK-DEMO-PKM-003", 1), ("HK-DEMO-ACC-008", 1)), False),
    (1, 35, "DELIVERED", (("HK-DEMO-MTG-015", 1), ("HK-DEMO-ACC-009", 1)), True),
    (2, 29, "SHIPPED", (("HK-DEMO-OP-021", 1), ("HK-DEMO-ACC-010", 1)), False),
    (3, 25, "CANCELLED", (("HK-DEMO-YGO-018", 1),), False),
    (4, 21, "DELIVERED", (("HK-DEMO-LOR-024", 1), ("HK-DEMO-LOR-025", 2)), False),
    (5, 17, "PREPARING", (("HK-DEMO-PKM-011", 1), ("HK-DEMO-ACC-027", 1)), False),
    (6, 13, "CONFIRMED", (("HK-DEMO-MTG-016", 2),), False),
    (7, 10, "SHIPPED", (("HK-DEMO-OP-022", 2), ("HK-DEMO-ACC-029", 1)), False),
    (0, 7, "DELIVERED", (("HK-DEMO-LOR-026", 1),), False),
    (1, 5, "PENDING", (("HK-DEMO-PKM-002", 1), ("HK-DEMO-ACC-028", 1)), False),
    (2, 3, "PREPARING", (("HK-DEMO-PKM-012", 1), ("HK-DEMO-PKM-014", 1)), False),
    (3, 1, "PENDING", (("HK-DEMO-YGO-019", 2), ("HK-DEMO-ACC-010", 1)), False),
)

CUSTOMER_DATA = (
    ("Aina", "Vega", "Madrid", "Calle de la Demo 1", "28001"),
    ("Leo", "Soler", "Barcelona", "Calle del Pixel 2", "08001"),
    ("Mara", "Costa", "Valencia", "Avenida del Juego 3", "46001"),
    ("Nico", "Ríos", "Sevilla", "Plaza de Pruebas 4", "41001"),
    ("Iria", "Lago", "Bilbao", "Calle del Dado 5", "48001"),
    ("Gael", "Mar", "Zaragoza", "Paseo de Cartas 6", "50001"),
    ("Noa", "Cruz", "Málaga", "Calle de la Tienda 7", "29001"),
    ("Eric", "Sol", "A Coruña", "Rúa de la Baraja 8", "15001"),
)

EVENT_RESULT_DATA = (
    (3, 0, 1, "30.00", "Vale de tienda de demostración"),
    (3, 1, 2, "24.00", "Lote de sobres de demostración"),
    (3, 2, 3, "18.00", "Accesorio TCG de demostración"),
    (4, 3, 1, "30.00", "Vale de tienda de demostración"),
    (4, 4, 2, "24.00", "Lote de sobres de demostración"),
    (4, 5, 3, "18.00", "Accesorio TCG de demostración"),
)


def _money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _ensure_customers(db: Session, created: dict[str, int]):
    from app.core.security import get_password_hash
    from app.models.address import Address
    from app.models.user import User

    customers = []
    for index, (first_name, last_name, city, street, postal_code) in enumerate(CUSTOMER_DATA, start=1):
        email = f"demo.customer{index:02d}@example.test"
        customer = db.query(User).filter(User.email == email).first()
        if customer is None:
            customer = User(
                first_name=first_name,
                last_name=last_name,
                email=email,
                password_hash=get_password_hash(secrets.token_urlsafe(32)),
                phone=f"+34 600 000 {100 + index}",
                role="CUSTOMER",
                status="ACTIVE",
            )
            db.add(customer)
            db.flush()
            created["customers"] += 1
        elif customer.role != "CUSTOMER" or customer.status != "ACTIVE":
            raise RuntimeError(f"La cuenta demo existente {email} no es un CUSTOMER activo; no se modificó.")

        recipient_name = f"{first_name} {last_name}"
        address = db.query(Address).filter(
            Address.user_id == customer.id,
            Address.street == street,
            Address.city == city,
        ).first()
        if address is None:
            db.add(Address(
                user_id=customer.id,
                recipient_name=recipient_name,
                phone=customer.phone,
                street=street,
                city=city,
                postal_code=postal_code,
                province=city,
                country="España",
                is_default=True,
            ))
            db.flush()
            created["addresses"] += 1
        customers.append(customer)
    return customers


def seed_demo_data(db: Session, admin_id: int | None) -> dict[str, int]:
    """Insert stable catalog, events, results, customers and orders once."""
    from app.models.address import Address
    from app.models.category import Category
    from app.models.coupon import Coupon
    from app.models.coupon_redemption import CouponRedemption
    from app.models.event import Event
    from app.models.event_result import EventRegistration, EventResult
    from app.models.order import Order, OrderItem
    from app.models.payment import Payment
    from app.models.product import Product
    from app.models.product_image import ProductImage
    from app.models.stock_movement import StockMovement
    from app.models.user import User

    created = {
        "customers": 0, "addresses": 0, "categories": 0, "products": 0,
        "images": 0, "stock_movements": 0, "events": 0,
        "registrations": 0, "results": 0, "orders": 0,
        "order_items": 0, "payments": 0, "coupons": 0,
        "coupon_redemptions": 0, "events_pending_admin": 0,
    }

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

    products: dict[str, Product] = {}
    for sku, name, category_name, description, price, stock, image_url, featured in PRODUCT_DATA:
        product = db.query(Product).filter(Product.sku == sku).first()
        if product is None:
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
                reason="Carga inicial del catálogo de demostración en holokai_test",
            ))
            created["stock_movements"] += 1
        products[sku] = product

        if image_url:
            image = db.query(ProductImage).filter(
                ProductImage.product_id == product.id,
                ProductImage.image_url == image_url,
            ).first()
            if image is None:
                main_image = db.query(ProductImage).filter(
                    ProductImage.product_id == product.id,
                    ProductImage.is_main.is_(True),
                ).first()
                if main_image is None:
                    db.add(ProductImage(
                        product_id=product.id,
                        image_url=image_url,
                        is_main=True,
                        position=0,
                    ))
                    created["images"] += 1

    customers = _ensure_customers(db, created)
    now = datetime.now().replace(microsecond=0)

    coupon = db.query(Coupon).filter(Coupon.code == "HOLOKAI-TEST-10").first()
    if coupon is None:
        coupon = Coupon(
            code="HOLOKAI-TEST-10",
            description="Descuento de demostración para holokai_test.",
            discount_type="PERCENTAGE",
            discount_value=Decimal("10.00"),
            min_purchase=Decimal("0.00"),
            max_uses=100,
            used_count=0,
            start_date=now - timedelta(days=60),
            end_date=now + timedelta(days=365),
            is_active=True,
        )
        db.add(coupon)
        db.flush()
        created["coupons"] += 1

    # Eventos celebrados y próximos. Sin ADMIN en el entorno aislado se
    # difieren, porque created_by es una FK obligatoria y no se inventan admins.
    events_by_title: dict[str, Event] = {}
    if admin_id is None:
        created["events_pending_admin"] = len(EVENT_DATA)
    else:
        admin = db.get(User, admin_id)
        if admin is None or admin.role != "ADMIN" or admin.status != "ACTIVE":
            raise RuntimeError("El usuario indicado no es un ADMIN activo; no se crearon eventos.")
        for title, description, game_name, days, capacity, prizes in EVENT_DATA:
            event = db.query(Event).filter(Event.title == title).first()
            if event is None:
                event_date = now + timedelta(days=days)
                event = Event(
                    title=title,
                    description=description,
                    event_type="TOURNAMENT",
                    game_name=game_name,
                    location="HOLOKAI · evento de demostración",
                    event_date=event_date,
                    end_date=event_date + timedelta(hours=3),
                    max_participants=capacity,
                    entry_fee=Decimal("0.00"),
                    prize_description=prizes,
                    status="COMPLETED" if days < 0 else "PUBLISHED",
                    created_by=admin_id,
                )
                db.add(event)
                db.flush()
                created["events"] += 1
            events_by_title[title] = event

        for event_index, customer_index, position, points, prize in EVENT_RESULT_DATA:
            event_title = EVENT_DATA[event_index][0]
            event = events_by_title[event_title]
            customer = customers[customer_index]
            registration = db.query(EventRegistration).filter(
                EventRegistration.event_id == event.id,
                EventRegistration.user_id == customer.id,
            ).first()
            if registration is None:
                registration = EventRegistration(
                    event_id=event.id,
                    user_id=customer.id,
                    status="ATTENDED",
                    payment_status="NOT_REQUIRED",
                )
                db.add(registration)
                db.flush()
                created["registrations"] += 1
            result = db.query(EventResult).filter(
                EventResult.event_id == event.id,
                EventResult.user_id == customer.id,
            ).first()
            if result is None:
                db.add(EventResult(
                    event_id=event.id,
                    user_id=customer.id,
                    position=position,
                    points=Decimal(points),
                    prize=prize,
                    notes=f"Clasificación de demostración · puesto {position}.",
                ))
                created["results"] += 1

    # Pedidos snapshots de dirección, precio, SKU e importe. Solo se reduce
    # stock al insertar un nuevo pedido no cancelado; los pedidos ya existentes
    # se conservan y no vuelven a generar movimientos.
    for order_index, (customer_index, days_ago, status, item_specs, use_coupon) in enumerate(ORDER_DATA, start=1):
        order_number = f"HK-TEST-DEMO-{order_index:04d}"
        if db.query(Order.id).filter(Order.order_number == order_number).first() is not None:
            continue

        customer = customers[customer_index]
        address = db.query(Address).filter(
            Address.user_id == customer.id,
            Address.is_default.is_(True),
        ).first()
        if address is None:
            raise RuntimeError(f"Falta dirección de demostración para {customer.email}.")

        chosen = [(products[sku], quantity) for sku, quantity in item_specs]
        subtotal = _money(sum((product.price * quantity for product, quantity in chosen), Decimal("0.00")))
        discount = _money(subtotal * coupon.discount_value / Decimal("100")) if use_coupon else Decimal("0.00")
        shipping = Decimal("0.00") if subtotal >= Decimal("60.00") else Decimal("4.95")
        total = _money(subtotal - discount + shipping)
        order = Order(
            order_number=order_number,
            user_id=customer.id,
            coupon_id=coupon.id if use_coupon else None,
            recipient_name=address.recipient_name,
            phone=address.phone,
            street=address.street,
            city=address.city,
            postal_code=address.postal_code,
            province=address.province,
            country=address.country,
            subtotal=subtotal,
            discount=discount,
            shipping_cost=shipping,
            total=total,
            status=status,
            created_at=now - timedelta(days=days_ago),
        )
        db.add(order)
        db.flush()
        created["orders"] += 1

        for product, quantity in chosen:
            line_total = _money(product.price * quantity)
            db.add(OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                product_sku=product.sku,
                unit_price=product.price,
                quantity=quantity,
                subtotal=line_total,
            ))
            created["order_items"] += 1

            if status != "CANCELLED":
                previous = product.stock
                if previous < quantity:
                    raise RuntimeError(f"Stock insuficiente para {product.sku}; seed cancelado.")
                product.stock = previous - quantity
                db.add(StockMovement(
                    product_id=product.id,
                    user_id=None,
                    movement_type="SALE",
                    quantity=quantity,
                    previous_stock=previous,
                    new_stock=product.stock,
                    reason=f"Pedido {order_number}",
                ))
                created["stock_movements"] += 1

        payment_status = "REFUNDED" if status == "CANCELLED" else "PENDING" if status == "PENDING" else "APPROVED"
        db.add(Payment(
            order_id=order.id,
            payment_method="SIMULATED",
            amount=total,
            status=payment_status,
            transaction_reference=f"DEMO-TEST-{order_index:04d}",
        ))
        created["payments"] += 1

        if use_coupon:
            coupon.used_count += 1
            db.add(CouponRedemption(
                coupon_id=coupon.id,
                user_id=customer.id,
                order_id=order.id,
                discount_applied=discount,
            ))
            created["coupon_redemptions"] += 1

    db.flush()
    return created


def main() -> int:
    try:
        from mysql_test_config import assert_selected_test_database, load_test_environment

        load_test_environment()
        from app.database.connection import SessionLocal, engine
        from app.models.user import User
        from mysql_guard import mysql_named_lock

        with engine.connect() as connection:
            assert_selected_test_database(connection)
        with mysql_named_lock(LOCK_NAME):
            with SessionLocal.begin() as db:
                admin = db.query(User).filter(
                    User.role == "ADMIN",
                    User.status == "ACTIVE",
                ).order_by(User.id).first()
                created = seed_demo_data(db, admin.id if admin else None)
        print("Inicialización de holokai_test terminada. Registros nuevos:")
        for table, count in created.items():
            print(f"  {table}: {count}")
        print("Seed idempotente: una segunda ejecución no duplica filas ni repite ventas.")
        if created["events_pending_admin"]:
            print("Los eventos quedan pendientes hasta crear manualmente un ADMIN de pruebas en holokai_test.")
        return 0
    except (IntegrityError, SQLAlchemyError, RuntimeError, OSError) as exc:
        print(f"No se pudo inicializar holokai_test: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
