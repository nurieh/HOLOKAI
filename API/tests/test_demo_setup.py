import unittest

from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker

from app.database.connection import Base
from app.models import (
    Category, CouponRedemption, Event,
    EventResult, Order, OrderItem, Payment, Product, ProductImage,
    StockMovement, User,
)
from app.core.security import verify_password
from bootstrap_admin import create_first_admin
from seed_demo_data import seed_demo_data


class DemoSetupTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine, autoflush=False)
        self.db = self.Session()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_first_admin_hashes_password_and_refuses_second_admin(self):
        password = "A-valid-demo-password-2026!"
        admin_id = create_first_admin(self.db, "owner@example.test", password)
        self.db.commit()
        admin = self.db.get(User, admin_id)
        self.assertEqual(admin.role, "ADMIN")
        self.assertNotEqual(admin.password_hash, password)
        self.assertTrue(verify_password(password, admin.password_hash))
        with self.assertRaisesRegex(ValueError, "ya existe una cuenta ADMIN"):
            create_first_admin(self.db, "second@example.test", "Another-valid-password-2026!")
        self.assertEqual(self.db.query(func.count(User.id)).scalar(), 1)

    def test_demo_seed_is_idempotent_and_respects_stock_and_foreign_keys(self):
        admin_id = create_first_admin(self.db, "seed-admin@example.test", "Seed-admin-password-2026!")
        self.db.commit()
        first = seed_demo_data(self.db, admin_id)
        self.db.commit()
        second = seed_demo_data(self.db, admin_id)
        self.db.commit()
        self.assertEqual(first["categories"], 6)
        self.assertEqual(first["products"], 29)
        self.assertEqual(first["images"], 2)
        self.assertEqual(first["events"], 5)
        self.assertEqual(first["results"], 6)
        self.assertEqual(first["registrations"], 6)
        self.assertEqual(first["customers"], 8)
        self.assertEqual(first["addresses"], 8)
        self.assertEqual(first["orders"], 12)
        self.assertEqual(first["order_items"], 21)
        self.assertEqual(first["payments"], 12)
        self.assertEqual(first["coupons"], 1)
        self.assertEqual(first["coupon_redemptions"], 1)
        self.assertEqual(second["categories"], 0)
        self.assertEqual(second["products"], 0)
        self.assertEqual(second["images"], 0)
        self.assertEqual(second["stock_movements"], 0)
        self.assertEqual(second["events"], 0)
        self.assertEqual(second["results"], 0)
        self.assertEqual(second["orders"], 0)
        self.assertEqual(second["order_items"], 0)
        self.assertEqual(second["payments"], 0)
        self.assertEqual(second["customers"], 0)
        self.assertEqual(self.db.query(func.count(Category.id)).scalar(), 6)
        self.assertEqual(self.db.query(func.count(Product.id)).scalar(), 29)
        self.assertEqual(self.db.query(func.count(ProductImage.id)).scalar(), 2)
        self.assertEqual(self.db.query(func.count(Event.id)).scalar(), 5)
        self.assertEqual(self.db.query(func.count(EventResult.id)).scalar(), 6)
        self.assertEqual(self.db.query(func.count(Order.id)).scalar(), 12)
        self.assertEqual(self.db.query(func.count(OrderItem.id)).scalar(), 21)
        self.assertEqual(self.db.query(func.count(Payment.id)).scalar(), 12)
        self.assertEqual(self.db.query(func.count(CouponRedemption.id)).scalar(), 1)
        for product in self.db.query(Product).all():
            movements = self.db.query(StockMovement).filter_by(product_id=product.id).all()
            self.assertEqual(movements[0].movement_type, "ENTRY")
            self.assertEqual((movements[0].previous_stock, movements[0].new_stock), (0, movements[0].quantity))
            self.assertEqual(movements[0].user_id, admin_id)
        for order in self.db.query(Order).all():
            self.assertGreater(len(order.items), 0)
            self.assertEqual(self.db.query(Payment).filter_by(order_id=order.id).count(), 1)
            self.assertIsNotNone(self.db.get(User, order.user_id))
        for result in self.db.query(EventResult).all():
            self.assertIsNotNone(self.db.get(Event, result.event_id))
            self.assertIsNotNone(self.db.get(User, result.user_id))

    def test_seed_without_admin_adds_catalog_without_fake_user_and_defers_events(self):
        result = seed_demo_data(self.db, admin_id=None)
        self.db.commit()
        again = seed_demo_data(self.db, admin_id=None)
        self.db.commit()
        self.assertEqual(result["categories"], 6)
        self.assertEqual(result["products"], 29)
        self.assertEqual(result["events"], 0)
        self.assertEqual(result["events_pending_admin"], 5)
        self.assertEqual(result["orders"], 12)
        self.assertEqual(self.db.query(func.count(StockMovement.id)).filter(StockMovement.user_id.is_(None)).scalar(), 49)
        self.assertEqual(self.db.query(func.count(StockMovement.id)).scalar(), 49)
        self.assertEqual(self.db.query(func.count(Event.id)).scalar(), 0)
        self.assertEqual(self.db.query(func.count(Order.id)).scalar(), 12)
        self.assertEqual(again["categories"], 0)
        self.assertEqual(again["products"], 0)
        self.assertEqual(again["stock_movements"], 0)


if __name__ == "__main__":
    unittest.main()
