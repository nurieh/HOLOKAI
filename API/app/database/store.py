"""Adaptador de compatibilidad para routers existentes, respaldado por SQLAlchemy."""

from collections.abc import Iterator, MutableMapping
from math import isqrt
from typing import Any

from sqlalchemy import inspect, select

from app.database.connection import current_session
from app.models.entities import Favorite, Order, OrderItem


def _column_names(model: type) -> set[str]:
    return {attribute.key for attribute in inspect(model).mapper.column_attrs}


class Record(dict):
    """Vista tipo dict compatible con las rutas actuales y enlazada a una fila ORM."""

    def __init__(self, row: Any, *, order_items: list[dict] | None = None):
        self._row = row
        data = {name: getattr(row, name) for name in _column_names(type(row))}
        if order_items is not None:
            data["items"] = order_items
        super().__init__(data)

    def __setitem__(self, key: str, value: Any) -> None:
        super().__setitem__(key, value)
        if key in _column_names(type(self._row)):
            setattr(self._row, key, value)

    def update(self, *args: Any, **kwargs: Any) -> None:
        values = dict(*args, **kwargs)
        for key, value in values.items():
            self[key] = value


class SQLStore(MutableMapping[int, Record]):
    """Interfaz compatible con los diccionarios preexistentes, respaldada por una tabla."""

    def __init__(self, model: type):
        self.model = model
        self.columns = _column_names(model)

    def _record(self, row: Any) -> Record:
        order_items = None
        if isinstance(row, Order):
            session = current_session()
            order_items = [
                Record(item)
                for item in session.scalars(select(OrderItem).where(OrderItem.order_id == row.id)).all()
            ]
        return Record(row, order_items=order_items)

    def __getitem__(self, key: int) -> Record:
        row = current_session().get(self.model, key)
        if row is None:
            raise KeyError(key)
        return self._record(row)

    def get(self, key: int, default: Any = None) -> Record | Any:
        row = current_session().get(self.model, key)
        return self._record(row) if row is not None else default

    def __setitem__(self, key: int, value: dict) -> None:
        session = current_session()
        # La base de datos asigna las claves primarias autoincrementales.
        row = self.model()
        values = dict(value)
        nested_items = values.pop("items", None) if self.model is Order else None
        allowed = self.columns - {"id"}

        session.add(row)

        for name, field_value in values.items():
            if name in allowed:
                setattr(row, name, field_value.value if hasattr(field_value, "value") else field_value)

        session.flush()
        value["id"] = row.id

        if isinstance(row, Order) and nested_items is not None:
            for item in nested_items:
                item_values = dict(item)
                item_values.pop("id", None)
                item_values["order_id"] = row.id
                item_row = OrderItem(**item_values)
                session.add(item_row)
                session.flush()
                if isinstance(item, dict):
                    item["id"] = item_row.id
                    item["order_id"] = row.id

    def add(self, value: dict) -> dict:
        self.__setitem__(0, value)
        return value

    def __delitem__(self, key: int) -> None:
        session = current_session()
        row = session.get(self.model, key)
        if row is None:
            raise KeyError(key)
        session.delete(row)

    def __iter__(self) -> Iterator[int]:
        session = current_session()
        return iter(session.scalars(select(self.model.id)).all())

    def __len__(self) -> int:
        return len(current_session().scalars(select(self.model.id)).all())

    def values(self) -> list[Record]:
        session = current_session()
        return [self._record(row) for row in session.scalars(select(self.model)).all()]

    def items(self) -> list[tuple[int, Record]]:
        return [(record["id"], record) for record in self.values()]


class FavoriteStore(MutableMapping[int, Record]):
    """Presenta la PK compuesta del SQL como un identificador API estable sin añadir columna."""

    @staticmethod
    def _encode(user_id: int, product_id: int) -> int:
        total = user_id + product_id
        return total * (total + 1) // 2 + product_id

    @staticmethod
    def _decode(favorite_id: int) -> tuple[int, int]:
        diagonal = (isqrt(8 * favorite_id + 1) - 1) // 2
        product_id = favorite_id - diagonal * (diagonal + 1) // 2
        return diagonal - product_id, product_id

    def __getitem__(self, key: int) -> Record:
        row = current_session().get(Favorite, self._decode(key))
        if row is None:
            raise KeyError(key)
        return Record(row, order_items=None) | {"id": key}

    def get(self, key: int, default: Any = None) -> Record | Any:
        try:
            return self[key]
        except (KeyError, ValueError):
            return default

    def __setitem__(self, key: int, value: dict) -> None:
        session = current_session()
        user_id, product_id = value["user_id"], value["product_id"]
        row = session.get(Favorite, (user_id, product_id))
        if row is None:
            row = Favorite(user_id=user_id, product_id=product_id)
            session.add(row)
            session.flush()
        value["id"] = self._encode(user_id, product_id)

    def add(self, value: dict) -> dict:
        self.__setitem__(0, value)
        return value

    def __delitem__(self, key: int) -> None:
        session = current_session()
        row = session.get(Favorite, self._decode(key))
        if row is None:
            raise KeyError(key)
        session.delete(row)

    def __iter__(self) -> Iterator[int]:
        return iter([record["id"] for record in self.values()])

    def __len__(self) -> int:
        return len(current_session().scalars(select(Favorite)).all())

    def values(self) -> list[Record]:
        session = current_session()
        result = []
        for row in session.scalars(select(Favorite)).all():
            favorite_id = self._encode(row.user_id, row.product_id)
            record = Record(row)
            record["id"] = favorite_id
            result.append(record)
        return result

    def items(self) -> list[tuple[int, Record]]:
        return [(record["id"], record) for record in self.values()]
