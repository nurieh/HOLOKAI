# API REST de HOLOKAI

## Contrato

FastAPI expone rutas bajo `/api/v1`. Los esquemas Pydantic validan las entradas y respuestas; el contrato OpenAPI generado desde las rutas ejecutables es la referencia detallada:

- [`API/docs/openapi.json`](../API/docs/openapi.json)
- [`API/docs/openapi.yaml`](../API/docs/openapi.yaml)
- Swagger UI: `/docs`; ReDoc: `/redoc`.

La especificación exportada contiene 42 paths y 75 operaciones. Comprueba el test `test_exported_openapi_matches_runtime_routes` al modificar routers.

## Áreas de rutas

| Área | Recursos principales |
|---|---|
| Identidad | `POST /auth/login`, registro y perfil en `/users` |
| Catálogo | `/categories`, `/products`, `/product-images` |
| Compra | `/addresses`, `/carts`, `/carts/{id}/items`, `/orders`, `/payments`, `/favorites` |
| Promociones | `/coupons` y validación/canje durante pedidos |
| Inventario | `/stock-movements`, `/products/{id}/stock-movements` |
| Comunidad | `/events`, inscripciones y resultados por evento |

Los métodos, parámetros, cuerpos, respuestas y códigos de estado se publican en el OpenAPI generado. Las operaciones privadas requieren JWT Bearer, salvo el registro y las rutas expresamente públicas. Las rutas administrativas comprueban rol `ADMIN` en backend.

## Autenticación y errores

`POST /api/v1/auth/login` recibe `application/x-www-form-urlencoded`, con `username` (correo) y `password`; devuelve `access_token` y `token_type`. El resto de datos usan JSON. En las llamadas privadas se envía `Authorization: Bearer <token>`.

La configuración requiere `SECRET_KEY` de al menos 32 caracteres y una base MySQL configurada mediante `DATABASE_URL` o `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` y `DB_NAME`. Una transacción SQLAlchemy por petición revierte las escrituras cuando hay error. La ausencia de configuración devuelve 503 en `/api/`; conflictos de integridad devuelven 409.

`API/verify_mysql.py` realiza una comprobación de solo lectura de conexión, tablas, columnas, claves primarias, foráneas y restricciones `UNIQUE` contra los modelos. El servidor de desarrollo toma `API_HOST`, `API_PORT` y `API_RELOAD` del entorno; no se debe habilitar recarga automática en producción.

## Persistencia y reglas

Las rutas usan los modelos SQLAlchemy que representan las 17 tablas del script MySQL fuente. Stock y movimiento se actualizan en una transacción; los pedidos guardan líneas históricas y ajustan stock; los canjes actualizan el contador del cupón; la inscripción serializa la comprobación de aforo. El script SQL existente debe cargarse antes de arrancar: la aplicación no altera automáticamente un esquema existente.

La suite automatizada comprueba flujos de persistencia en SQLite efímero. Es una base de pruebas, no una alternativa de almacenamiento de producción. La integración con un servidor MySQL debe validarse en el entorno de despliegue.
