"""Database/route integration tests using an isolated SQLite test database."""

import unittest
from datetime import datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.connection import Base
from app.models import Address, Cart, Category, Coupon, Event, Order, Product, StockMovement, User
from app.routers import addresses, auth, cart_items, carts, categories, coupons, events, favorites, orders, payments, product_images, products, stock_movements, users
from app.core.dependencies import get_current_user
from app.schemas.address import AddressCreate, AddressResponse, AddressUpdate
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate
from app.schemas.event import EventCreate, EventResponse, EventStatus, EventUpdate
from app.schemas.event_result import EventResultCreate, EventResultResponse, EventResultUpdate
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate
from app.schemas.coupon import CouponCreate, CouponDiscountType
from app.schemas.cart import CartCheckout, CartResponse, CartStatus
from app.schemas.cart_item import CartItemCreate, CartItemUpdate
from app.schemas.favorite import FavoriteCreate, FavoriteResponse
from app.schemas.order import OrderCreate, OrderItemCreate, OrderResponse
from app.schemas.payment import PaymentCreate, PaymentStatus, PaymentUpdate
from app.schemas.product_image import ProductImageCreate, ProductImageResponse, ProductImageUpdate
from app.schemas.stock_movement import StockMovementCreate, StockMovementType
from app.schemas.user import UserCreate, UserPasswordChange, UserProfileUpdate, UserResponse


class CatalogCrudIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite+pysqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine, expire_on_commit=False)
        self.db = self.Session()
        self.db.add(
            User(
                first_name="Test",
                email="test@example.invalid",
                password_hash="test-hash",
                role="CUSTOMER",
                status="ACTIVE",
            )
        )
        self.db.commit()
        self.admin = {"id": 1}

    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(self.engine)
        self.engine.dispose()

    def test_category_create_read_update_and_deactivate(self):
        row = categories.create_category(
            CategoryCreate(name="Test category", description="temporary"),
            db=self.db,
            current_admin=self.admin,
        )
        self.assertEqual(CategoryResponse.model_validate(row).name, "Test category")
        self.assertEqual(categories.get_category(row.id, db=self.db).id, row.id)

        updated = categories.update_category(
            row.id,
            CategoryUpdate(description="updated"),
            db=self.db,
            current_admin=self.admin,
        )
        self.assertEqual(updated.description, "updated")
        categories.delete_category(row.id, db=self.db, current_admin=self.admin)
        self.assertEqual(categories.get_categories(db=self.db), [])

    def test_product_create_read_update_and_deactivate(self):
        category = Category(name="Test category", is_active=True)
        self.db.add(category)
        self.db.commit()
        row = products.create_product(
            ProductCreate(
                category_id=category.id,
                name="Test product",
                sku="TEST-001",
                price=Decimal("2.50"),
                stock=4,
            ),
            db=self.db,
            current_admin=self.admin,
        )
        self.assertEqual(ProductResponse.model_validate(row).sku, "TEST-001")
        self.assertEqual(products.get_product(row.id, db=self.db).id, row.id)

        updated = products.update_product(
            row.id,
            ProductUpdate(price=Decimal("3.00")),
            db=self.db,
            current_admin=self.admin,
        )
        self.assertEqual(updated.price, Decimal("3.00"))
        products.delete_product(row.id, db=self.db, current_admin=self.admin)
        self.assertEqual(
            products.get_products(
                product_status=None,
                page=1,
                limit=20,
                db=self.db,
            ),
            [],
        )

    def test_event_create_read_update_and_cancel(self):
        start = datetime(2030, 1, 1, 12, 0)
        row = events.create_event(
            EventCreate(
                title="Test event",
                location="Test venue",
                event_date=start,
                end_date=start + timedelta(hours=2),
                max_participants=8,
                entry_fee=Decimal("1.00"),
            ),
            db=self.db,
            current_admin=self.admin,
        )
        self.assertEqual(EventResponse.model_validate(row).title, "Test event")
        self.assertEqual(events.get_event(row.id, db=self.db).id, row.id)

        updated = events.update_event(
            row.id,
            EventUpdate(title="Updated event"),
            db=self.db,
            current_admin=self.admin,
        )
        self.assertEqual(updated.title, "Updated event")
        events.cancel_event(row.id, db=self.db, current_admin=self.admin)
        self.assertEqual(self.db.get(Event, row.id).status, "CANCELLED")

    def test_user_registration_login_profile_and_password_change(self):
        row = users.create_user(
            UserCreate(first_name="Mobile", email="mobile@example.test", password="InitialPass123"),
            db=self.db,
        )
        self.assertEqual(UserResponse.model_validate(row).email, "mobile@example.test")
        login = auth.login(
            form_data=SimpleNamespace(username="MOBILE@example.test", password="InitialPass123"),
            db=self.db,
        )
        current = get_current_user(token=login["access_token"], db=self.db)
        self.assertEqual(current["id"], row.id)

        updated = users.update_my_profile(
            UserProfileUpdate(first_name="Updated"),
            db=self.db,
            current_user=current,
        )
        self.assertEqual(updated.first_name, "Updated")
        result = users.change_my_password(
            UserPasswordChange(current_password="InitialPass123", new_password="AnotherPass123"),
            db=self.db,
            current_user=current,
        )
        self.assertIn("message", result)

    def test_address_create_list_update_and_delete(self):
        owner = {
            "id": self.admin["id"],
            "role": "ADMIN",
        }
        first = addresses.create_address(
            AddressCreate(
                recipient_name="Admin User", phone="555", street="Main 1",
                city="Madrid", postal_code="28001", province="Madrid", is_default=True,
            ),
            db=self.db,
            current_user=owner,
        )
        second = addresses.create_address(
            AddressCreate(
                recipient_name="Admin User", phone="555", street="Main 2",
                city="Madrid", postal_code="28001", province="Madrid", is_default=True,
            ),
            db=self.db,
            current_user=owner,
        )
        self.assertFalse(self.db.get(Address, first.id).is_default)
        self.assertTrue(AddressResponse.model_validate(second).is_default)
        updated = addresses.update_address(
            second.id,
            AddressUpdate(city="Valencia"),
            db=self.db,
            current_user=owner,
        )
        self.assertEqual(updated.city, "Valencia")
        self.assertEqual(len(addresses.get_addresses(is_default=True, skip=0, limit=100, db=self.db, current_user=owner)), 1)
        result = addresses.delete_address(second.id, db=self.db, current_user=owner)
        self.assertEqual(result["address_id"], second.id)

    def test_order_coupon_stock_movements_and_payment(self):
        category = Category(name="Order category", is_active=True)
        self.db.add(category)
        self.db.commit()
        product = Product(
            category_id=category.id,
            name="Order product",
            sku="ORDER-001",
            price=Decimal("3.00"),
            stock=6,
            status="ACTIVE",
            is_featured=False,
            is_new=False,
        )
        self.db.add(product)
        self.db.commit()
        coupon = coupons.create_coupon(
            CouponCreate(
                code="SAVE10",
                discount_type=CouponDiscountType.PERCENTAGE,
                discount_value=Decimal("10.00"),
            ),
            db=self.db,
            current_admin=self.admin,
        )
        customer = {"id": self.admin["id"], "role": "CUSTOMER"}
        payload = OrderCreate(
            items=[OrderItemCreate(product_id=product.id, quantity=2)],
            recipient_name="Test customer",
            phone="555",
            street="Main 1",
            city="Madrid",
            postal_code="28001",
            province="Madrid",
            coupon_code="save10",
        )
        order = orders._create_order(payload, customer, self.db)
        self.assertEqual(OrderResponse.model_validate(order).items[0].product_sku, "ORDER-001")
        self.assertEqual(order.discount, Decimal("0.60"))
        self.assertEqual(self.db.get(Product, product.id).stock, 4)
        self.assertEqual(self.db.get(Coupon, coupon.id).used_count, 1)
        self.assertEqual(self.db.query(StockMovement).count(), 1)

        orders.cancel_order(order.id, db=self.db, current_user=customer)
        self.assertEqual(self.db.get(Product, product.id).stock, 6)

        second = orders._create_order(
            payload.model_copy(update={"items": [OrderItemCreate(product_id=product.id, quantity=1)], "coupon_code": None}),
            customer,
            self.db,
        )
        payment = payments.create_payment(
            PaymentCreate(order_id=second.id),
            db=self.db,
            current_user=customer,
        )
        payment = payments.update_payment(
            payment.id,
            PaymentUpdate(status=PaymentStatus.APPROVED),
            db=self.db,
            current_admin=self.admin,
        )
        self.assertEqual(payment.status, PaymentStatus.APPROVED.value)
        self.assertEqual(self.db.get(Order, second.id).status, "CONFIRMED")

    def test_cart_checkout_favorites_and_product_images(self):
        category = Category(name="Mobile category", is_active=True)
        self.db.add(category)
        self.db.commit()
        product = Product(
            category_id=category.id,
            name="Mobile product",
            sku="MOBILE-001",
            price=Decimal("4.00"),
            stock=5,
            status="ACTIVE",
            is_featured=False,
            is_new=True,
        )
        self.db.add(product)
        self.db.commit()
        customer = {"id": self.admin["id"], "role": "CUSTOMER"}

        cart = carts.create_cart(db=self.db, current_user=customer)
        self.assertEqual(CartResponse.model_validate(cart).status, CartStatus.ACTIVE)
        item = cart_items.add_cart_item(cart.id, CartItemCreate(product_id=product.id, quantity=2), db=self.db, current_user=customer)
        self.assertEqual(item.quantity, 2)
        item = cart_items.update_cart_item(cart.id, item.id, CartItemUpdate(quantity=1), db=self.db, current_user=customer)
        self.assertEqual(item.quantity, 1)

        favorite = favorites.add_favorite(FavoriteCreate(product_id=product.id), db=self.db, current_user=customer)
        self.assertEqual(FavoriteResponse.model_validate(favorite).product_id, product.id)
        self.assertEqual(len(favorites.get_favorites(db=self.db, current_user=customer)), 1)
        favorites.delete_favorite(product.id, db=self.db, current_user=customer)

        image = product_images.create_product_image(
            ProductImageCreate(image_url="https://example.test/one.png", is_main=True),
            product_id=product.id,
            db=self.db,
            current_admin=self.admin,
        )
        second_image = product_images.create_product_image(
            ProductImageCreate(image_url="https://example.test/two.png", is_main=True),
            product_id=product.id,
            db=self.db,
            current_admin=self.admin,
        )
        self.assertEqual(ProductImageResponse.model_validate(second_image).product_id, product.id)
        self.assertFalse(product_images.get_product_image_by_id(product.id, image.id, db=self.db).is_main)
        product_images.update_product_image(
            ProductImageUpdate(position=2), product.id, second_image.id, db=self.db, current_admin=self.admin
        )

        order = carts.checkout_cart(
            cart.id,
            CartCheckout(
                recipient_name="Mobile customer", phone="555", street="Main 2",
                city="Madrid", postal_code="28001", province="Madrid",
            ),
            db=self.db,
            current_user=customer,
        )
        self.assertEqual(OrderResponse.model_validate(order).items[0].quantity, 1)
        self.assertEqual(self.db.get(Cart, cart.id).status, "CONVERTED")
        with self.assertRaises(HTTPException) as repeated_checkout:
            carts.checkout_cart(
                cart.id,
                CartCheckout(
                    recipient_name="Mobile customer", phone="555", street="Main 2",
                    city="Madrid", postal_code="28001", province="Madrid",
                ),
                db=self.db,
                current_user=customer,
            )
        self.assertEqual(repeated_checkout.exception.status_code, 400)

    def test_inventory_adjustments_and_tournament_results(self):
        category = Category(name="Tournament category", is_active=True)
        self.db.add(category)
        self.db.commit()
        product = Product(
            category_id=category.id,
            name="Tournament prize",
            sku="TOURNAMENT-001",
            price=Decimal("8.00"),
            stock=8,
            status="ACTIVE",
            is_featured=False,
            is_new=False,
        )
        self.db.add(product)
        self.db.commit()
        entry = stock_movements.create_stock_movement(
            StockMovementCreate(product_id=product.id, movement_type=StockMovementType.ENTRY, quantity=2, reason="Restock"),
            db=self.db,
            current_admin=self.admin,
        )
        sale = stock_movements.create_stock_movement(
            StockMovementCreate(product_id=product.id, movement_type=StockMovementType.SALE, quantity=3),
            db=self.db,
            current_admin=self.admin,
        )
        self.assertEqual((entry.previous_stock, entry.new_stock), (8, 10))
        self.assertEqual((sale.previous_stock, sale.new_stock), (10, 7))
        self.assertEqual(len(stock_movements.get_product_stock_movements(product.id, db=self.db, current_admin=self.admin)), 2)

        start = datetime(2030, 1, 1, 12, 0)
        event = events.create_event(
            EventCreate(
                title="Registration event", location="Test venue", event_date=start,
                max_participants=1, entry_fee=Decimal("0.00"),
            ),
            db=self.db,
            current_admin=self.admin,
        )
        events.update_event(event.id, EventUpdate(status=EventStatus.PUBLISHED), db=self.db, current_admin=self.admin)
        customer = {"id": self.admin["id"], "role": "CUSTOMER"}
        registration = events.register_for_event(event.id, db=self.db, current_user=customer)
        self.assertEqual(registration.status, "CONFIRMED")
        self.assertEqual(self.db.get(Event, event.id).status, "FULL")
        events.cancel_my_event_registration(event.id, db=self.db, current_user=customer)
        self.assertEqual(self.db.get(Event, event.id).status, "PUBLISHED")
        events.register_for_event(event.id, db=self.db, current_user=customer)
        events.update_event(event.id, EventUpdate(status=EventStatus.COMPLETED), db=self.db, current_admin=self.admin)
        result = events.create_event_result(
            event.id,
            EventResultCreate(user_id=customer["id"], position=1, points=Decimal("10.00"), prize="Booster"),
            db=self.db,
            current_admin=self.admin,
        )
        self.assertEqual(EventResultResponse.model_validate(result).position, 1)
        updated = events.update_event_result(
            event.id, result.id, EventResultUpdate(points=Decimal("12.00")), db=self.db, current_admin=self.admin
        )
        self.assertEqual(updated.points, Decimal("12.00"))
        self.assertEqual(len(events.get_event_results(event.id, db=self.db)), 1)


if __name__ == "__main__":
    unittest.main()
