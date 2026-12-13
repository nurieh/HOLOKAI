import unittest

from sqlalchemy.exc import IntegrityError

from app.routers.products import _integrity_error_detail
from app.schemas.product import ProductCreate, ProductUpdate


class ProductSkuTests(unittest.TestCase):
    def test_create_and_update_skus_are_trimmed_and_canonicalized(self):
        create = ProductCreate(
            category_id=1,
            name="Producto válido",
            sku="  hk-abc-01  ",
            price="1.00",
        )
        update = ProductUpdate(sku=" hk-xyz-02 ")
        self.assertEqual(create.sku, "HK-ABC-01")
        self.assertEqual(update.sku, "HK-XYZ-02")
        with self.assertRaises(ValueError):
            ProductCreate(category_id=1, name="Producto válido", sku="   ", price="1.00")

    def test_integrity_errors_are_not_all_reported_as_sku_conflicts(self):
        duplicate = IntegrityError("insert", {}, Exception(1062, "Duplicate entry for key 'uk_products_sku'"))
        category = IntegrityError("insert", {}, Exception(1452, "fk_products_category_id"))
        other = IntegrityError("insert", {}, Exception(3819, "check constraint"))
        self.assertIn("SKU", _integrity_error_detail(duplicate)[0])
        self.assertIn("categoría", _integrity_error_detail(category)[0])
        self.assertNotIn("SKU", _integrity_error_detail(other)[0])


if __name__ == "__main__":
    unittest.main()
