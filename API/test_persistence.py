"""Pruebas de integración SQL para el backend."""

import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


os.environ.setdefault("SECRET_KEY", "automated-tests-only-key-with-at-least-thirty-two-bytes")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.core.security import get_password_hash  # noqa: E402
from app.database.connection import Base, configure_database, get_session_factory  # noqa: E402
from app.main import app  # noqa: E402
from app.models.entities import User  # noqa: E402
from app.schemas.user import UserRole, UserStatus  # noqa: E402


@pytest.fixture
def client():
    configure_database("sqlite://")
    from app.database.connection import engine

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    session = get_session_factory()()
    session.add(User(
        first_name="Administración",
        last_name="HOLOKAI",
        email="admin@test.local",
        password_hash=get_password_hash("Admin-test-123"),
        role=UserRole.ADMIN,
        status=UserStatus.ACTIVE,
    ))
    session.commit()
    session.close()
    with TestClient(app) as test_client:
        yield test_client
    Base.metadata.drop_all(engine)


def login(client: TestClient, email: str, password: str) -> dict[str, str]:
    response = client.post("/api/v1/auth/login", data={"username": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def admin_headers(client):
    return login(client, "admin@test.local", "Admin-test-123")


@pytest.fixture
def customer_headers(client):
    response = client.post("/api/v1/users/", json={
        "first_name": "Cliente",
        "last_name": "Prueba",
        "email": "cliente@test.local",
        "password": "Cliente-test-123",
    })
    assert response.status_code == 201, response.text
    return login(client, "cliente@test.local", "Cliente-test-123")


def create_category(client, headers):
    response = client.post("/api/v1/categories/", headers=headers, json={
        "name": "Cartas TCG",
        "description": "Categoría de pruebas",
        "is_active": True,
    })
    assert response.status_code == 201, response.text
    return response.json()["id"]


def create_product(client, headers, category_id, *, stock=8):
    response = client.post("/api/v1/products/", headers=headers, json={
        "category_id": category_id,
        "name": "Sobre de prueba",
        "sku": f"TEST-{stock}",
        "description": "Producto para integración",
        "price": "4.50",
        "stock": stock,
        "status": "ACTIVE",
    })
    assert response.status_code == 201, response.text
    return response.json()


def test_catalog_crud_is_persisted(client, admin_headers):
    category_id = create_category(client, admin_headers)
    product = create_product(client, admin_headers, category_id)
    fetched = client.get(f"/api/v1/products/{product['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["sku"] == product["sku"]

    updated = client.put(
        f"/api/v1/products/{product['id']}",
        headers=admin_headers,
        json={"name": "Sobre actualizado"},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["name"] == "Sobre actualizado"
    deleted = client.delete(f"/api/v1/products/{product['id']}", headers=admin_headers)
    assert deleted.status_code == 200
    assert client.get(f"/api/v1/products/{product['id']}").status_code == 404


def test_order_payment_stock_and_favorites(client, admin_headers, customer_headers):
    category_id = create_category(client, admin_headers)
    product = create_product(client, admin_headers, category_id)
    favorite = client.post("/api/v1/favorites/", headers=customer_headers, json={"product_id": product["id"]})
    assert favorite.status_code == 201, favorite.text
    assert favorite.json()["product_id"] == product["id"]

    order = client.post("/api/v1/orders/", headers=customer_headers, json={
        "items": [{"product_id": product["id"], "quantity": 2}],
        "recipient_name": "Cliente Prueba",
        "phone": "600000000",
        "street": "Calle Mayor 1",
        "city": "Madrid",
        "postal_code": "28001",
        "province": "Madrid",
        "country": "España",
    })
    assert order.status_code == 201, order.text
    assert order.json()["items"][0]["quantity"] == 2
    assert client.get(f"/api/v1/products/{product['id']}").json()["stock"] == 6

    payment = client.post("/api/v1/payments/", headers=customer_headers, json={
        "order_id": order.json()["id"], "payment_method": "SIMULATED",
    })
    assert payment.status_code == 201, payment.text
    approved = client.put(
        f"/api/v1/payments/{payment.json()['id']}",
        headers=admin_headers,
        json={"status": "APPROVED"},
    )
    assert approved.status_code == 200, approved.text
    assert client.get(f"/api/v1/orders/{order.json()['id']}", headers=customer_headers).json()["status"] == "CONFIRMED"

    movement = client.post("/api/v1/stock-movements", headers=admin_headers, json={
        "product_id": product["id"], "movement_type": "ENTRY", "quantity": 3,
        "reason": "Reposición de prueba",
    })
    assert movement.status_code == 201, movement.text
    assert (movement.json()["previous_stock"], movement.json()["new_stock"]) == (6, 9)
    movements = client.get(f"/api/v1/products/{product['id']}/stock-movements", headers=admin_headers)
    assert movements.status_code == 200
    assert len(movements.json()) == 3
    assert {movement["movement_type"] for movement in movements.json()} == {"SALE", "ENTRY"}

    second_order = client.post("/api/v1/orders/", headers=customer_headers, json={
        "items": [{"product_id": product["id"], "quantity": 1}],
        "recipient_name": "Cliente Prueba",
        "phone": "600000000",
        "street": "Calle Mayor 1",
        "city": "Madrid",
        "postal_code": "28001",
        "province": "Madrid",
    })
    assert second_order.status_code == 201, second_order.text
    cancelled = client.post(f"/api/v1/orders/{second_order.json()['id']}/cancel", headers=customer_headers)
    assert cancelled.status_code == 200, cancelled.text
    assert client.get(f"/api/v1/products/{product['id']}").json()["stock"] == 9
    movements = client.get(f"/api/v1/products/{product['id']}/stock-movements", headers=admin_headers)
    assert {movement["movement_type"] for movement in movements.json()} == {"SALE", "ENTRY", "RETURN"}
    adjustment = client.put(f"/api/v1/products/{product['id']}", headers=admin_headers, json={"stock": 7})
    assert adjustment.status_code == 200, adjustment.text
    latest = client.get(f"/api/v1/products/{product['id']}/stock-movements", headers=admin_headers).json()[0]
    assert (latest["movement_type"], latest["previous_stock"], latest["new_stock"]) == ("ADJUSTMENT", 9, 7)


def test_address_image_cart_checkout_and_coupon(client, admin_headers, customer_headers):
    category_id = create_category(client, admin_headers)
    product = create_product(client, admin_headers, category_id)
    address = client.post("/api/v1/addresses/", headers=customer_headers, json={
        "recipient_name": "Cliente Prueba", "phone": "600000000", "street": "Calle Mayor 1",
        "city": "Madrid", "postal_code": "28001", "province": "Madrid", "is_default": True,
    })
    assert address.status_code == 201 and address.json()["is_default"] is True
    updated_address = client.put(f"/api/v1/addresses/{address.json()['id']}", headers=customer_headers, json={"city": "Alcalá"})
    assert updated_address.status_code == 200 and updated_address.json()["city"] == "Alcalá"

    image = client.post(f"/api/v1/products/{product['id']}/images/", headers=admin_headers, json={
        "image_url": "https://example.test/card.png", "is_main": True,
    })
    assert image.status_code == 201, image.text
    assert client.get(f"/api/v1/products/{product['id']}/images/").json()[0]["is_main"] is True

    coupon = client.post("/api/v1/coupons/", headers=admin_headers, json={
        "code": "PRUEBA10", "discount_type": "PERCENTAGE", "discount_value": "10.00",
        "min_purchase": "1.00", "max_uses": 1,
    })
    assert coupon.status_code == 201, coupon.text
    cart = client.post("/api/v1/carts/", headers=customer_headers)
    assert cart.status_code == 201, cart.text
    item = client.post(f"/api/v1/carts/{cart.json()['id']}/items", headers=customer_headers, json={
        "product_id": product["id"], "quantity": 2,
    })
    assert item.status_code == 201, item.text
    checkout = client.post(f"/api/v1/carts/{cart.json()['id']}/checkout", headers=customer_headers, json={
        "recipient_name": "Cliente Prueba", "phone": "600000000", "street": "Calle Mayor 1",
        "city": "Madrid", "postal_code": "28001", "province": "Madrid", "coupon_code": "PRUEBA10",
    })
    assert checkout.status_code == 201, checkout.text
    assert checkout.json()["discount"] == "0.90"
    assert client.get(f"/api/v1/coupons/{coupon.json()['id']}", headers=admin_headers).json()["used_count"] == 1
    assert client.get(f"/api/v1/carts/{cart.json()['id']}", headers=customer_headers).json()["status"] == "CONVERTED"


def test_event_registration_capacity_and_results(client, admin_headers, customer_headers):
    event = client.post("/api/v1/events/", headers=admin_headers, json={
        "title": "Torneo de prueba",
        "location": "Madrid",
        "event_date": (datetime.now() + timedelta(days=2)).isoformat(),
        "max_participants": 1,
    })
    assert event.status_code == 201, event.text
    event_id = event.json()["id"]
    published = client.put(
        f"/api/v1/events/{event_id}", headers=admin_headers,
        json={"status": "PUBLISHED"},
    )
    assert published.status_code == 200, published.text

    registration = client.post(f"/api/v1/events/{event_id}/registrations", headers=customer_headers)
    assert registration.status_code == 201, registration.text
    assert registration.json()["status"] == "CONFIRMED"
    second_user = client.post("/api/v1/users/", json={
        "first_name": "Segundo", "last_name": "Cliente",
        "email": "segundo@test.local", "password": "Cliente-test-123",
    })
    assert second_user.status_code == 201, second_user.text
    second_headers = login(client, "segundo@test.local", "Cliente-test-123")
    waiting = client.post(f"/api/v1/events/{event_id}/registrations", headers=second_headers)
    assert waiting.status_code == 201, waiting.text
    assert waiting.json()["status"] == "WAITLIST"
    result = client.post(f"/api/v1/events/{event_id}/results", headers=admin_headers, json={
        "user_id": registration.json()["user_id"],
        "position": 1,
        "points": "10.00",
        "prize": "Sobre",
    })
    assert result.status_code == 201, result.text
    assert client.get(f"/api/v1/events/{event_id}/results").json()[0]["position"] == 1
    cancelled = client.delete(f"/api/v1/events/{event_id}/registrations/me", headers=customer_headers)
    assert cancelled.status_code == 204
    promoted = client.get(f"/api/v1/events/{event_id}/registrations", headers=admin_headers)
    second_registration = next(row for row in promoted.json() if row["user_id"] == second_user.json()["id"])
    assert second_registration["status"] == "CONFIRMED"


def test_exported_openapi_matches_runtime_routes():
    import json

    exported = json.loads((Path(__file__).parent / "docs" / "openapi.json").read_text(encoding="utf-8"))
    assert exported["paths"] == app.openapi()["paths"]


def test_authentication_and_admin_authorization(client, customer_headers):
    invalid = client.post("/api/v1/auth/login", data={
        "username": "cliente@test.local", "password": "incorrecta",
    })
    assert invalid.status_code == 401
    denied = client.get("/api/v1/users/", headers=customer_headers)
    assert denied.status_code == 403
    own_profile = client.get("/api/v1/users/me", headers=customer_headers)
    assert own_profile.status_code == 200
    assert "password_hash" not in own_profile.json()
