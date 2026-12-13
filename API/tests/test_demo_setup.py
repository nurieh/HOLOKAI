import unittest

from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker

from app.database.connection import Base
from app.models import Category, Event, Product, ProductImage, StockMovement, User
from app.core.security import verify_password
from bootstrap_admin import create_first_admin
from seed_demo_data import seed_demo_data


class DemoSetupTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        self.tables = [
            User.__table__, Category.__table__, Product.__table__,
            ProductImage.__table__, StockMovement.__table__, Event.__table__,
        ]
        Base.metadata.create_all(self.engine, tables=self.tables)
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
        self.assertEqual(first, {"categories": 5, "products": 10, "images": 2, "stock_movements": 10, "events": 3, "events_pending_admin": 0})
        self.assertEqual(second, {"categories": 0, "products": 0, "images": 0, "stock_movements": 0, "events": 0, "events_pending_admin": 0})
        self.assertEqual(self.db.query(func.count(Category.id)).scalar(), 5)
        self.assertEqual(self.db.query(func.count(Product.id)).scalar(), 10)
        self.assertEqual(self.db.query(func.count(ProductImage.id)).scalar(), 2)
        self.assertEqual(self.db.query(func.count(StockMovement.id)).scalar(), 10)
        self.assertEqual(self.db.query(func.count(Event.id)).scalar(), 3)
        for product in self.db.query(Product).all():
            movement = self.db.query(StockMovement).filter_by(product_id=product.id).one()
            self.assertEqual((movement.previous_stock, movement.new_stock), (0, product.stock))
            self.assertEqual(movement.user_id, admin_id)

    def test_seed_without_admin_adds_catalog_without_fake_user_and_defers_events(self):
        result = seed_demo_data(self.db, admin_id=None)
        self.db.commit()
        again = seed_demo_data(self.db, admin_id=None)
        self.db.commit()
        self.assertEqual(result["categories"], 5)
        self.assertEqual(result["products"], 10)
        self.assertEqual(result["events"], 0)
        self.assertEqual(result["events_pending_admin"], 3)
        self.assertEqual(self.db.query(func.count(StockMovement.id)).filter(StockMovement.user_id.is_(None)).scalar(), 10)
        self.assertEqual(self.db.query(func.count(Event.id)).scalar(), 0)
        self.assertEqual(again["categories"], 0)
        self.assertEqual(again["products"], 0)
        self.assertEqual(again["stock_movements"], 0)


if __name__ == "__main__":
    unittest.main()
