"""Write-path MySQL integration scenario. Requires a disposable holokai_test schema."""

from __future__ import annotations

import json
import os
import secrets
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from decimal import Decimal
from pathlib import Path

from dotenv import dotenv_values

API_DIR = Path(__file__).resolve().parent
TEST_ENV = API_DIR / ".env.mysql-test"
SCHEMA_FILE = API_DIR / "tests" / "mysql" / "schema.json"


def load_test_environment() -> None:
    if not TEST_ENV.is_file():
        raise SystemExit(
            "No existe API/.env.mysql-test. Prepara la base aislada siguiendo "
            "API/tests/mysql/README.md. No se ha conectado a MySQL."
        )
    values = dotenv_values(TEST_ENV)
    for key, value in values.items():
        if value is not None:
            os.environ[key] = value
    if os.environ.get("DB_NAME") != "holokai_test":
        raise SystemExit(
            "SEGURIDAD: DB_NAME debe ser exactamente holokai_test. "
            "No se ha abierto ninguna conexión de escritura."
        )
    required = ("SECRET_KEY", "DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT")
    missing = [key for key in required if not os.environ.get(key)]
    if missing:
        raise SystemExit("Faltan campos en API/.env.mysql-test: " + ", ".join(missing))


def assert_schema(engine) -> None:
    from sqlalchemy import inspect, text

    expected = json.loads(SCHEMA_FILE.read_text(encoding="utf-8"))
    with engine.connect() as connection:
        database = connection.execute(text("SELECT DATABASE()")).scalar_one()
        if database != "holokai_test":
            raise SystemExit(f"SEGURIDAD: conexión a {database!r}, se cancela.")
        inspector = inspect(connection)
        actual_tables = sorted(inspector.get_table_names())
        if actual_tables != sorted(expected):
            raise SystemExit(
                f"El test DB tiene tablas distintas: {actual_tables}; "
                f"se esperaban {sorted(expected)}."
            )
        for table, wanted in expected.items():
            columns = [
                {
                    "name": item["name"],
                    "type": str(item["type"]),
                    "nullable": item["nullable"],
                    "default": str(item["default"]) if item["default"] is not None else None,
                }
                for item in inspector.get_columns(table)
            ]
            indexes = sorted(
                [
                    {"name": item["name"], "unique": bool(item["unique"]), "columns": item["column_names"]}
                    for item in inspector.get_indexes(table)
                ],
                key=lambda item: item["name"] or "",
            )
            foreign_keys = sorted(
                [
                    {
                        "name": item["name"],
                        "columns": item["constrained_columns"],
                        "table": item["referred_table"],
                        "ref_columns": item["referred_columns"],
                    }
                    for item in inspector.get_foreign_keys(table)
                ],
                key=lambda item: item["name"] or "",
            )
            actual = {"columns": columns, "indexes": indexes, "foreign_keys": foreign_keys}
            if actual != wanted:
                raise SystemExit(f"El esquema de prueba difiere de la huella original en {table}.")
    print("Esquema de pruebas verificado: 17 tablas; columnas, índices y FKs coinciden.")


def require(response, expected: int, label: str):
    if response.status_code != expected:
        raise AssertionError(f"{label}: HTTP {response.status_code}; esperado {expected}: {response.text}")
    return response


def direct_sql_checks(ids: dict[str, int], token: str) -> None:
    from app.database.connection import SessionLocal
    from app.models import Address, Category, Coupon, Favorite, Order, Product, ProductImage, StockMovement, User

    with SessionLocal() as db:
        product = db.get(Product, ids["order_product"])
        assert product is not None and product.stock == 3, "El stock MySQL debe quedar en 3 tras vender 2 unidades."
        assert product.price == 12, "El precio actualizado no persistió."
        assert db.get(Product, ids["deleted_product"]).status == "INACTIVE", "DELETE del catálogo debe desactivar el producto."
        assert db.query(Category).filter_by(id=ids["category"], name=token + " categoría editada").first()
        image = db.get(ProductImage, ids["image"])
        assert image and image.image_url.endswith("-changed.png") and image.is_main
        assert db.query(Favorite).filter_by(user_id=ids["customer"], product_id=ids["order_product"]).first()
        assert db.query(Address).filter_by(id=ids["address"], city="Madrid QA edit").first()
        coupon = db.get(Coupon, ids["coupon"])
        assert coupon and coupon.used_count == 1
        order = db.get(Order, ids["order"])
        assert order and order.discount == Decimal("2.40") and order.total == Decimal("21.60")
        assert len(order.items) == 1 and order.items[0].quantity == 2
        movement = db.query(StockMovement).filter_by(product_id=product.id, reason=f"Pedido {order.order_number}").one()
        assert (movement.previous_stock, movement.new_stock, movement.quantity, movement.movement_type) == (5, 3, 2, "SALE")
        assert db.get(User, ids["customer"]) is not None
    print("SQL directo verificado: producto, categoría, imagen, favorito, dirección, cupón, pedido, detalle y movimiento.")


def restart_api_and_check(product_id: int, order_id: int, customer_token: str) -> None:
    from app.database.connection import engine

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    environment = os.environ.copy()
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=API_DIR,
        env=environment,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        base = f"http://127.0.0.1:{port}/api/v1"
        headers = {"Authorization": f"Bearer {customer_token}"}
        deadline = time.time() + 20
        while time.time() < deadline:
            try:
                request = urllib.request.Request(base + f"/products/{product_id}")
                with urllib.request.urlopen(request, timeout=1) as response:
                    assert response.status == 200
                    assert json.loads(response.read())["id"] == product_id
                request = urllib.request.Request(base + f"/orders/{order_id}", headers=headers)
                with urllib.request.urlopen(request, timeout=2) as response:
                    order = json.loads(response.read())
                    assert order["id"] == order_id and len(order["items"]) == 1
                print("Persistencia verificada después de reiniciar un proceso FastAPI independiente.")
                return
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                if process.poll() is not None:
                    raise RuntimeError("La API de pruebas terminó al arrancar.")
                time.sleep(0.25)
        raise TimeoutError("La API de pruebas no respondió dentro de 20 segundos.")
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
        engine.dispose()


def run() -> None:
    load_test_environment()

    from fastapi.testclient import TestClient
    from sqlalchemy import text
    from app.core.security import get_password_hash
    from app.database.connection import SessionLocal, engine
    from app.main import app
    from app.models import User

    assert_schema(engine)
    with engine.connect() as connection:
        assert connection.execute(text("SELECT DATABASE()")).scalar_one() == "holokai_test"

    run_id = secrets.token_hex(5).upper()
    marker = "QA_" + run_id
    admin_email = f"{marker.lower()}_admin@example.invalid"
    admin_password = secrets.token_urlsafe(28)
    with SessionLocal() as db:
        admin = User(
            first_name=marker + " Admin",
            email=admin_email,
            password_hash=get_password_hash(admin_password),
            role="ADMIN",
            status="ACTIVE",
        )
        db.add(admin)
        db.commit()
        admin_id = admin.id

    ids: dict[str, int] = {"admin": admin_id}
    with TestClient(app) as client:
        login = require(client.post("/api/v1/auth/login", data={"username": admin_email, "password": admin_password}), 200, "admin login").json()
        admin_headers = {"Authorization": "Bearer " + login["access_token"]}

        customer_email = f"{marker.lower()}_customer@example.invalid"
        customer_password = secrets.token_urlsafe(24)
        customer = require(
            client.post("/api/v1/users/", json={"first_name": marker + " Customer", "email": customer_email, "password": customer_password}),
            201,
            "create customer",
        ).json()
        ids["customer"] = customer["id"]
        customer_login = require(client.post("/api/v1/auth/login", data={"username": customer_email, "password": customer_password}), 200, "customer login").json()
        customer_headers = {"Authorization": "Bearer " + customer_login["access_token"]}

        category = require(client.post("/api/v1/categories/", headers=admin_headers, json={"name": marker + " categoría", "description": "MySQL QA"}), 201, "create category").json()
        ids["category"] = category["id"]
        category = require(client.put(f"/api/v1/categories/{category['id']}", headers=admin_headers, json={"name": marker + " categoría editada"}), 200, "update category").json()

        deleted = require(client.post("/api/v1/products/", headers=admin_headers, json={"category_id": category["id"], "name": marker + " producto de baja", "sku": marker + "-DELETE", "price": "1.00", "stock": 1}), 201, "create deletion-check product").json()
        ids["deleted_product"] = deleted["id"]
        require(client.delete(f"/api/v1/products/{deleted['id']}", headers=admin_headers), 200, "deactivate product")

        product = require(client.post("/api/v1/products/", headers=admin_headers, json={"category_id": category["id"], "name": marker + " producto integración", "sku": marker + "-ORDER", "description": "QA initial", "price": "10.00", "stock": 5}), 201, "create order product").json()
        ids["order_product"] = product["id"]
        require(client.put(f"/api/v1/products/{product['id']}", headers=admin_headers, json={"description": "QA updated", "price": "12.00"}), 200, "update product")
        duplicate = client.post("/api/v1/products/", headers=admin_headers, json={"category_id": category["id"], "name": marker + " SKU duplicado", "sku": marker + "-ORDER", "price": "1.00", "stock": 1})
        require(duplicate, 409, "duplicate SKU")

        image = require(client.post(f"/api/v1/products/{product['id']}/images/", headers=admin_headers, json={"image_url": f"https://example.invalid/{marker.lower()}.png", "is_main": True}), 201, "create image").json()
        image = require(client.put(f"/api/v1/products/{product['id']}/images/{image['id']}", headers=admin_headers, json={"image_url": f"https://example.invalid/{marker.lower()}-changed.png"}), 200, "update image").json()
        ids["image"] = image["id"]
        require(client.get(f"/api/v1/products/{product['id']}/images/"), 200, "read images")

        require(client.post("/api/v1/favorites/", headers=customer_headers, json={"product_id": product["id"]}), 201, "create favorite")
        require(client.get("/api/v1/favorites/", headers=customer_headers), 200, "read favorites")
        require(client.delete(f"/api/v1/favorites/{product['id']}", headers=customer_headers), 204, "delete favorite")
        # Re-add so the direct persistence check can verify the favorite row.
        require(client.post("/api/v1/favorites/", headers=customer_headers, json={"product_id": product["id"]}), 201, "recreate favorite for persistence check")

        address = require(client.post("/api/v1/addresses/", headers=customer_headers, json={"recipient_name": marker + " Customer", "phone": "555000001", "street": "QA Street 1", "city": "Madrid", "postal_code": "28001", "province": "Madrid", "is_default": True}), 201, "create address").json()
        ids["address"] = address["id"]
        require(client.put(f"/api/v1/addresses/{address['id']}", headers=customer_headers, json={"city": "Madrid QA edit"}), 200, "update address")
        require(client.get("/api/v1/addresses/", headers=customer_headers), 200, "read addresses")

        coupon = require(client.post("/api/v1/coupons/", headers=admin_headers, json={"code": marker + "10", "description": "QA coupon", "discount_type": "PERCENTAGE", "discount_value": "10.00", "min_purchase": "0.00", "max_uses": 10, "is_active": True}), 201, "create coupon").json()
        ids["coupon"] = coupon["id"]
        require(client.post("/api/v1/coupons/validate", headers=customer_headers, json={"code": marker + "10", "purchase_amount": "24.00"}), 200, "validate coupon")

        cart = require(client.post("/api/v1/carts/", headers=customer_headers), 201, "create cart").json()
        require(client.post(f"/api/v1/carts/{cart['id']}/items", headers=customer_headers, json={"product_id": product["id"], "quantity": 2}), 201, "add cart item")
        order = require(client.post(f"/api/v1/carts/{cart['id']}/checkout", headers=customer_headers, json={"recipient_name": marker + " Customer", "phone": "555000001", "street": "QA Street 1", "city": "Madrid", "postal_code": "28001", "province": "Madrid", "country": "España", "coupon_code": marker + "10"}), 201, "checkout") .json()
        ids["order"] = order["id"]
        assert len(order["items"]) == 1
        assert Decimal(str(order["discount"])) == Decimal("2.40")
        assert Decimal(str(order["total"])) == Decimal("21.60")
        require(client.get(f"/api/v1/orders/{order['id']}", headers=customer_headers), 200, "read order detail")

    direct_sql_checks(ids, marker)
    restart_api_and_check(ids["order_product"], ids["order"], customer_login["access_token"])
    print(f"MySQL API integration PASSED. Test marker: {marker}; DB: holokai_test. No credentials printed.")


if __name__ == "__main__":
    run()
