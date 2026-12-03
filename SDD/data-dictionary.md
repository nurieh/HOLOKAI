# HOLOKAI · Diccionario de datos

> Fuente: script SQL definitivo de la base de datos `holokai`.
> Documentos relacionados: [`database.md`](database.md) (organización y reglas generales) y [`data-model.md`](data-model.md) (diagrama y cardinalidades).

## 1. Cómo leer este diccionario

- Los nombres de tablas, columnas y restricciones son los del SQL, sin traducir.
- **Clave:** `PK` clave primaria, `FK` clave foránea, `—` ninguna.
- **Nulo:** el script no usa `NOT NULL` en las columnas. La obligatoriedad se impone con restricciones `nn_<tabla>_<campo>` (`CHECK (campo IS NOT NULL)`). Se indica **No** cuando existe esa restricción o el campo es clave primaria, y **Sí** en el resto.
- **Restricciones:** se indica el nombre de la restricción cuando está definido en el SQL. Las columnas sin `nn_` pueden tener valor por defecto (`DEFAULT`).
- `UNSIGNED` significa que el entero no admite valores negativos.
- Todas las tablas usan `ENGINE=InnoDB`, juego de caracteres `utf8mb4` y colación `utf8mb4_0900_ai_ci`.
- El script no define campos UUID. Las claves son enteros autoincrementales.
- Los índices que se mencionan son los que InnoDB crea de forma implícita para claves primarias, `UNIQUE` y claves foráneas. No hay `CREATE INDEX` explícitos.

## Índice de tablas

1. [`users`](#1-users)
2. [`addresses`](#2-addresses)
3. [`categories`](#3-categories)
4. [`coupons`](#4-coupons)
5. [`products`](#5-products)
6. [`product_images`](#6-product_images)
7. [`carts`](#7-carts)
8. [`cart_items`](#8-cart_items)
9. [`favorites`](#9-favorites)
10. [`orders`](#10-orders)
11. [`order_items`](#11-order_items)
12. [`payments`](#12-payments)
13. [`stock_movements`](#13-stock_movements)
14. [`coupon_redemptions`](#14-coupon_redemptions)
15. [`events`](#15-events)
16. [`event_registrations`](#16-event_registrations)
17. [`event_results`](#17-event_results)

---

## 1. `users`

Almacena las cuentas de la plataforma. Un mismo modelo sirve para clientes (app Android) y administradores (app de escritorio), que se distinguen por el campo `role`.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_users_id` | Identificador único del usuario. |
| first_name | VARCHAR(80) | — | No | `nn_users_first_name` | Nombre. |
| last_name | VARCHAR(120) | — | Sí | — | Apellidos. |
| email | VARCHAR(190) | — | No | `nn_users_email`, `uk_users_email` UNIQUE | Correo electrónico, no repetible entre cuentas. |
| password_hash | VARCHAR(255) | — | No | `nn_users_password_hash` | Hash de la contraseña. El algoritmo lo define el backend (pendiente de confirmar). |
| phone | VARCHAR(25) | — | Sí | — | Teléfono de contacto. |
| avatar_url | VARCHAR(500) | — | Sí | — | URL de la imagen de perfil. |
| role | ENUM('CUSTOMER','ADMIN') | — | No | DEFAULT 'CUSTOMER', `nn_users_role`, `chk_users_role` | Rol del usuario: cliente o administrador. |
| status | ENUM('ACTIVE','INACTIVE','BLOCKED') | — | No | DEFAULT 'ACTIVE', `nn_users_status`, `chk_users_status` | Estado de la cuenta. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha de creación. |
| updated_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | Fecha de la última modificación. |

**Índices:** `PRIMARY (id)`, `uk_users_email (email)`.

---

## 2. `addresses`

Direcciones de envío guardadas por cada usuario. Un usuario puede tener varias, pero solo una predeterminada.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_addresses_id` | Identificador de la dirección. |
| user_id | BIGINT UNSIGNED | FK | No | `nn_addresses_user_id`, `fk_addresses_user_id` → `users(id)` ON UPDATE CASCADE ON DELETE CASCADE | Usuario propietario. |
| recipient_name | VARCHAR(160) | — | No | `nn_addresses_recipient_name` | Nombre del destinatario. |
| phone | VARCHAR(25) | — | No | `nn_addresses_phone` | Teléfono de contacto para el envío. |
| street | VARCHAR(220) | — | No | `nn_addresses_street` | Calle y número. |
| city | VARCHAR(100) | — | No | `nn_addresses_city` | Ciudad. |
| postal_code | VARCHAR(15) | — | No | `nn_addresses_postal_code` | Código postal. |
| province | VARCHAR(100) | — | No | `nn_addresses_province` | Provincia. |
| country | VARCHAR(100) | — | No | DEFAULT 'España', `nn_addresses_country` | País. |
| is_default | BOOLEAN | — | Sí | DEFAULT FALSE | Indica si es la dirección predeterminada del usuario. |
| default_user_id | BIGINT UNSIGNED GENERATED ALWAYS AS (CASE WHEN is_default = TRUE THEN user_id ELSE NULL END) STORED | — | Sí | `uk_addresses_one_default` UNIQUE | Columna generada: contiene `user_id` solo si la dirección es predeterminada. Con el `UNIQUE` garantiza una única dirección predeterminada por usuario. No se escribe a mano. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha de creación. |

**Índices:** `PRIMARY (id)`, índice de la FK `user_id`, `uk_addresses_one_default (default_user_id)`.

---

## 3. `categories`

Categorías del catálogo. Admiten jerarquía mediante una relación con ellas mismas (`parent_id`).

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_categories_id` | Identificador de la categoría. |
| name | VARCHAR(100) | — | No | `nn_categories_name`, `uk_categories_name` UNIQUE | Nombre de la categoría, no repetible. |
| description | TEXT | — | Sí | — | Descripción de la categoría. |
| image_url | VARCHAR(500) | — | Sí | — | URL de la imagen de la categoría. |
| parent_id | BIGINT UNSIGNED | FK | Sí | `fk_categories_parent_id` → `categories(id)` ON UPDATE CASCADE ON DELETE SET NULL | Categoría padre. `NULL` si es de primer nivel. |
| is_active | BOOLEAN | — | No | DEFAULT TRUE, `nn_categories_is_active` | Indica si la categoría está activa. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha de creación. |

**Índices:** `PRIMARY (id)`, `uk_categories_name (name)`, índice de la FK `parent_id`.

---

## 4. `coupons`

Cupones de descuento, porcentuales o de importe fijo, con límites de uso y de fechas.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_coupons_id` | Identificador del cupón. |
| code | VARCHAR(50) | — | No | `nn_coupons_code`, `uk_coupons_code` UNIQUE | Código que introduce el cliente. |
| description | VARCHAR(255) | — | Sí | — | Descripción del cupón. |
| discount_type | ENUM('PERCENTAGE','FIXED') | — | No | `nn_coupons_discount_type` | Tipo de descuento: porcentaje o importe fijo. |
| discount_value | DECIMAL(10,2) | — | No | `nn_coupons_discount_value`, `chk_coupons_discount_value` (> 0), `chk_coupons_percentage` | Valor del descuento. Si el tipo es `PERCENTAGE`, no puede superar 100. |
| min_purchase | DECIMAL(10,2) | — | No | DEFAULT 0.00, `nn_coupons_min_purchase`, `chk_coupons_min_purchase` (>= 0) | Importe mínimo de compra para aplicar el cupón. |
| max_uses | INT UNSIGNED | — | Sí | `chk_coupons_usage` | Número máximo de usos. El `CHECK` admite `NULL`, que se interpreta como sin límite (pendiente de confirmar en el backend). |
| used_count | INT UNSIGNED | — | No | DEFAULT 0, `nn_coupons_used_count`, `chk_coupons_usage` | Número de veces que se ha usado. No puede superar `max_uses` si este tiene valor. |
| start_date | DATETIME | — | Sí | `chk_coupons_dates` | Inicio de validez. |
| end_date | DATETIME | — | Sí | `chk_coupons_dates` | Fin de validez. Debe ser posterior a `start_date` cuando ambas existen. |
| is_active | BOOLEAN | — | No | DEFAULT TRUE, `nn_coupons_is_active` | Indica si el cupón está activo. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha de creación. |

**Restricciones de tabla:**
- `chk_coupons_percentage`: `discount_type <> 'PERCENTAGE' OR discount_value <= 100`.
- `chk_coupons_usage`: `max_uses IS NULL OR used_count <= max_uses`.
- `chk_coupons_dates`: `start_date IS NULL OR end_date IS NULL OR start_date < end_date`.

**Índices:** `PRIMARY (id)`, `uk_coupons_code (code)`.

---

## 5. `products`

Productos del catálogo de la tienda.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_products_id` | Identificador del producto. |
| category_id | BIGINT UNSIGNED | FK | No | `nn_products_category_id`, `fk_products_category_id` → `categories(id)` ON UPDATE CASCADE ON DELETE RESTRICT | Categoría del producto. |
| name | VARCHAR(180) | — | No | `nn_products_name` | Nombre del producto. |
| sku | VARCHAR(80) | — | No | `nn_products_sku`, `uk_products_sku` UNIQUE | Código de referencia único del producto. |
| description | TEXT | — | Sí | — | Descripción del producto. |
| price | DECIMAL(10,2) | — | No | `nn_products_price`, `chk_products_price` (>= 0) | Precio de venta. |
| stock | INT UNSIGNED | — | No | DEFAULT 0, `nn_products_stock` | Unidades disponibles. |
| status | ENUM('ACTIVE','INACTIVE','OUT_OF_STOCK') | — | No | DEFAULT 'ACTIVE', `nn_products_status`, `chk_products_status` | Estado del producto. |
| is_featured | BOOLEAN | — | Sí | DEFAULT FALSE | Indica si es un producto destacado. |
| is_new | BOOLEAN | — | Sí | DEFAULT FALSE | Indica si es una novedad. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha de creación. |
| updated_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | Fecha de la última modificación. |

**Índices:** `PRIMARY (id)`, `uk_products_sku (sku)`, índice de la FK `category_id`.

---

## 6. `product_images`

Imágenes de cada producto. Cada producto puede tener varias, ordenadas por `position`, y una sola principal.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_product_images_id` | Identificador de la imagen. |
| product_id | BIGINT UNSIGNED | FK | No | `nn_product_images_product_id`, `fk_product_images_product_id` → `products(id)` ON UPDATE CASCADE ON DELETE CASCADE | Producto al que pertenece. |
| image_url | VARCHAR(500) | — | No | `nn_product_images_image_url` | URL de la imagen. |
| is_main | BOOLEAN | — | No | DEFAULT FALSE, `nn_product_images_is_main` | Indica si es la imagen principal. |
| main_product_id | BIGINT UNSIGNED GENERATED ALWAYS AS (CASE WHEN is_main = TRUE THEN product_id ELSE NULL END) STORED | — | Sí | `uk_product_images_main` UNIQUE | Columna generada: contiene `product_id` solo si la imagen es principal. Con el `UNIQUE` garantiza una única imagen principal por producto. No se escribe a mano. |
| position | INT UNSIGNED | — | No | DEFAULT 0, `nn_product_images_position` | Orden de la imagen en la galería. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha de creación. |

**Índices:** `PRIMARY (id)`, índice de la FK `product_id`, `uk_product_images_main (main_product_id)`.

---

## 7. `carts`

Carritos de compra. Cada usuario puede tener varios a lo largo del tiempo, pero solo uno activo a la vez.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_carts_id` | Identificador del carrito. |
| user_id | BIGINT UNSIGNED | FK | No | `nn_carts_user_id`, `fk_carts_user_id` → `users(id)` ON UPDATE CASCADE ON DELETE CASCADE | Usuario propietario. |
| status | ENUM('ACTIVE','CONVERTED','ABANDONED') | — | No | DEFAULT 'ACTIVE', `nn_carts_status`, `chk_carts_status` | Estado del carrito: activo, convertido en pedido o abandonado. |
| active_user_id | BIGINT UNSIGNED GENERATED ALWAYS AS (CASE WHEN status = 'ACTIVE' THEN user_id ELSE NULL END) STORED | — | Sí | `uk_carts_active_user` UNIQUE | Columna generada: contiene `user_id` solo si el carrito está activo. Con el `UNIQUE` garantiza un único carrito activo por usuario. No se escribe a mano. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha de creación. |
| updated_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | Fecha de la última modificación. |

**Índices:** `PRIMARY (id)`, índice de la FK `user_id`, `uk_carts_active_user (active_user_id)`.

---

## 8. `cart_items`

Líneas de un carrito: qué productos contiene y en qué cantidad.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_cart_items_id` | Identificador de la línea. |
| cart_id | BIGINT UNSIGNED | FK | No | `nn_cart_items_cart_id`, `fk_cart_items_cart_id` → `carts(id)` ON UPDATE CASCADE ON DELETE CASCADE | Carrito al que pertenece. |
| product_id | BIGINT UNSIGNED | FK | No | `nn_cart_items_product_id`, `fk_cart_items_product_id` → `products(id)` ON UPDATE CASCADE ON DELETE RESTRICT | Producto añadido. |
| quantity | INT UNSIGNED | — | No | `nn_cart_items_quantity`, `chk_cart_items_quantity` (> 0) | Cantidad de unidades. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha en que se añadió. |

**Restricciones de tabla:** `uk_cart_items_cart_product` UNIQUE `(cart_id, product_id)`: un producto aparece una sola vez por carrito, y para aumentar unidades se modifica `quantity`.

**Índices:** `PRIMARY (id)`, `uk_cart_items_cart_product (cart_id, product_id)`, índice de la FK `product_id`.

---

## 9. `favorites`

Productos marcados como favoritos por los usuarios. Es una tabla intermedia N:M entre `users` y `products`.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| user_id | BIGINT UNSIGNED | PK, FK | No | `nn_favorites_user_id`, `fk_favorites_user_id` → `users(id)` ON UPDATE CASCADE ON DELETE CASCADE | Usuario que marca el favorito. |
| product_id | BIGINT UNSIGNED | PK, FK | No | `nn_favorites_product_id`, `fk_favorites_product_id` → `products(id)` ON UPDATE CASCADE ON DELETE CASCADE | Producto marcado como favorito. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha en que se marcó. |

**Clave primaria compuesta:** `pk_favorites_user_product` sobre `(user_id, product_id)`. Impide que un usuario marque dos veces el mismo producto.

**Índices:** `PRIMARY (user_id, product_id)`, índice de la FK `product_id`.

---

## 10. `orders`

Pedidos realizados por los clientes. Guarda una copia de los datos de envío y de los importes en el momento de la compra.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_orders_id` | Identificador del pedido. |
| order_number | VARCHAR(40) | — | No | `nn_orders_order_number`, `uk_orders_order_number` UNIQUE | Número de pedido visible para el cliente. |
| user_id | BIGINT UNSIGNED | FK | No | `nn_orders_user_id`, `fk_orders_user_id` → `users(id)` ON UPDATE CASCADE ON DELETE RESTRICT | Cliente que realiza el pedido. |
| coupon_id | BIGINT UNSIGNED | FK | Sí | `fk_orders_coupon_id` → `coupons(id)` ON UPDATE CASCADE ON DELETE SET NULL | Cupón aplicado, si lo hay. |
| recipient_name | VARCHAR(160) | — | No | `nn_orders_recipient_name` | Destinatario (copia de la dirección en el momento del pedido). |
| phone | VARCHAR(25) | — | No | `nn_orders_phone` | Teléfono de contacto del envío. |
| street | VARCHAR(220) | — | No | `nn_orders_street` | Calle y número de envío. |
| city | VARCHAR(100) | — | No | `nn_orders_city` | Ciudad de envío. |
| postal_code | VARCHAR(15) | — | No | `nn_orders_postal_code` | Código postal de envío. |
| province | VARCHAR(100) | — | No | `nn_orders_province` | Provincia de envío. |
| country | VARCHAR(100) | — | No | DEFAULT 'España', `nn_orders_country` | País de envío. |
| subtotal | DECIMAL(10,2) | — | No | `nn_orders_subtotal`, `chk_orders_subtotal` (>= 0) | Suma de las líneas antes de descuento y envío. |
| discount | DECIMAL(10,2) | — | No | DEFAULT 0.00, `nn_orders_discount`, `chk_orders_discount` | Descuento aplicado. No puede ser negativo ni mayor que `subtotal`. |
| shipping_cost | DECIMAL(10,2) | — | No | DEFAULT 0.00, `nn_orders_shipping_cost`, `chk_orders_shipping` (>= 0) | Gastos de envío. |
| total | DECIMAL(10,2) | — | No | `nn_orders_total`, `chk_orders_total` | Importe final. Debe cumplir `total = subtotal - discount + shipping_cost`. |
| status | ENUM('PENDING','CONFIRMED','PREPARING','SHIPPED','DELIVERED','CANCELLED') | — | No | DEFAULT 'PENDING', `nn_orders_status`, `chk_orders_status` | Estado del pedido. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha de creación. |
| updated_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | Fecha de la última modificación. |

**Índices:** `PRIMARY (id)`, `uk_orders_order_number (order_number)`, índices de las FK `user_id` y `coupon_id`.

---

## 11. `order_items`

Líneas de un pedido. Conserva nombre, SKU y precio unitario del producto en el momento de la compra.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_order_items_id` | Identificador de la línea. |
| order_id | BIGINT UNSIGNED | FK | No | `nn_order_items_order_id`, `fk_order_items_order_id` → `orders(id)` ON UPDATE CASCADE ON DELETE CASCADE | Pedido al que pertenece. |
| product_id | BIGINT UNSIGNED | FK | No | `nn_order_items_product_id`, `fk_order_items_product_id` → `products(id)` ON UPDATE CASCADE ON DELETE RESTRICT | Producto comprado. |
| product_name | VARCHAR(180) | — | No | `nn_order_items_product_name` | Nombre del producto en el momento de la compra. |
| product_sku | VARCHAR(80) | — | No | `nn_order_items_product_sku` | SKU del producto en el momento de la compra. |
| unit_price | DECIMAL(10,2) | — | No | `nn_order_items_unit_price`, `chk_order_items_price` (>= 0) | Precio unitario aplicado. |
| quantity | INT UNSIGNED | — | No | `nn_order_items_quantity`, `chk_order_items_quantity` (> 0) | Unidades compradas. |
| subtotal | DECIMAL(10,2) | — | No | `nn_order_items_subtotal`, `chk_order_items_subtotal` | Importe de la línea. Debe cumplir `subtotal = unit_price * quantity`. |

**Índices:** `PRIMARY (id)`, índices de las FK `order_id` y `product_id`.

---

## 12. `payments`

Pagos asociados a los pedidos.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_payments_id` | Identificador del pago. |
| order_id | BIGINT UNSIGNED | FK | No | `nn_payments_order_id`, `fk_payments_order_id` → `orders(id)` ON UPDATE CASCADE ON DELETE RESTRICT | Pedido al que corresponde. |
| payment_method | ENUM('CARD','PAYPAL','SIMULATED') | — | No | DEFAULT 'SIMULATED', `nn_payments_payment_method` | Método de pago. `SIMULATED` representa un pago simulado. |
| amount | DECIMAL(10,2) | — | No | `nn_payments_amount`, `chk_payments_amount` (>= 0) | Importe del pago. |
| status | ENUM('PENDING','APPROVED','REJECTED','REFUNDED') | — | No | DEFAULT 'PENDING', `nn_payments_status`, `chk_payments_status` | Estado del pago. |
| transaction_reference | VARCHAR(120) | — | Sí | `uk_payments_transaction_reference` UNIQUE | Referencia de la transacción, no repetible cuando existe. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha de creación. |

**Índices:** `PRIMARY (id)`, índice de la FK `order_id`, `uk_payments_transaction_reference (transaction_reference)`.

---

## 13. `stock_movements`

Histórico de movimientos de inventario de cada producto.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_stock_movements_id` | Identificador del movimiento. |
| product_id | BIGINT UNSIGNED | FK | No | `nn_stock_movements_product_id`, `fk_stock_movements_product_id` → `products(id)` ON UPDATE CASCADE ON DELETE RESTRICT | Producto afectado. |
| user_id | BIGINT UNSIGNED | FK | Sí | `fk_stock_movements_user_id` → `users(id)` ON UPDATE CASCADE ON DELETE SET NULL | Usuario que registró el movimiento. Se conserva el movimiento si el usuario se elimina. |
| movement_type | ENUM('ENTRY','SALE','RETURN','ADJUSTMENT') | — | No | `nn_stock_movements_type` | Tipo de movimiento: entrada, venta, devolución o ajuste. |
| quantity | INT UNSIGNED | — | No | `nn_stock_movements_quantity`, `chk_stock_movements_quantity` (> 0) | Unidades del movimiento. |
| previous_stock | INT UNSIGNED | — | No | `nn_stock_movements_previous_stock` | Stock antes del movimiento. |
| new_stock | INT UNSIGNED | — | No | `nn_stock_movements_new_stock` | Stock después del movimiento. |
| reason | VARCHAR(255) | — | Sí | — | Motivo o comentario del movimiento. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha del movimiento. |

**Índices:** `PRIMARY (id)`, índices de las FK `product_id` y `user_id`.

---

## 14. `coupon_redemptions`

Registro del uso de un cupón en un pedido. Tabla intermedia entre `coupons`, `users` y `orders`.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_coupon_redemptions_id` | Identificador del canje. |
| coupon_id | BIGINT UNSIGNED | FK | No | `nn_coupon_redemptions_coupon_id`, `fk_coupon_redemptions_coupon_id` → `coupons(id)` ON UPDATE CASCADE ON DELETE RESTRICT | Cupón canjeado. |
| user_id | BIGINT UNSIGNED | FK | No | `nn_coupon_redemptions_user_id`, `fk_coupon_redemptions_user_id` → `users(id)` ON UPDATE CASCADE ON DELETE RESTRICT | Usuario que lo canjea. |
| order_id | BIGINT UNSIGNED | FK | No | `nn_coupon_redemptions_order_id`, `fk_coupon_redemptions_order_id` → `orders(id)` ON UPDATE CASCADE ON DELETE RESTRICT | Pedido en el que se aplica. |
| discount_applied | DECIMAL(10,2) | — | No | `nn_coupon_redemptions_discount`, `chk_coupon_redemptions_discount` (>= 0) | Descuento realmente aplicado. |
| redeemed_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha del canje. |

**Restricciones de tabla:**
- `uk_coupon_redemptions_coupon_user` UNIQUE `(coupon_id, user_id)`: un usuario solo puede canjear un cupón una vez.
- `uk_coupon_redemptions_order` UNIQUE `(order_id)`: un pedido admite como máximo un canje.

**Índices:** `PRIMARY (id)`, `uk_coupon_redemptions_coupon_user (coupon_id, user_id)`, `uk_coupon_redemptions_order (order_id)`, índice de la FK `user_id`.

---

## 15. `events`

Eventos organizados por la tienda: torneos, lanzamientos, talleres, etc.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_events_id` | Identificador del evento. |
| title | VARCHAR(180) | — | No | `nn_events_title` | Título del evento. |
| description | TEXT | — | Sí | — | Descripción del evento. |
| event_type | ENUM('TOURNAMENT','RELEASE','CASUAL','WORKSHOP','SPECIAL') | — | No | DEFAULT 'TOURNAMENT', `nn_events_event_type` | Tipo de evento. |
| game_name | VARCHAR(100) | — | Sí | — | Juego al que corresponde el evento. |
| image_url | VARCHAR(500) | — | Sí | — | URL de la imagen del evento. |
| location | VARCHAR(220) | — | No | `nn_events_location` | Lugar de celebración. |
| event_date | DATETIME | — | No | `nn_events_event_date`, `chk_events_dates` | Fecha y hora de inicio. |
| end_date | DATETIME | — | Sí | `chk_events_dates` | Fecha y hora de fin. Debe ser posterior a `event_date` cuando existe. |
| max_participants | INT UNSIGNED | — | No | `nn_events_max_participants`, `chk_events_capacity` (> 0) | Aforo máximo. |
| entry_fee | DECIMAL(10,2) | — | No | DEFAULT 0.00, `nn_events_entry_fee`, `chk_events_entry_fee` (>= 0) | Precio de inscripción. |
| prize_description | TEXT | — | Sí | — | Descripción de los premios. |
| status | ENUM('DRAFT','PUBLISHED','FULL','CANCELLED','COMPLETED') | — | No | DEFAULT 'DRAFT', `nn_events_status` | Estado del evento. |
| created_by | BIGINT UNSIGNED | FK | No | `nn_events_created_by`, `fk_events_created_by` → `users(id)` ON UPDATE CASCADE ON DELETE RESTRICT | Usuario que creó el evento. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha de creación. |
| updated_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | Fecha de la última modificación. |

**Nota:** `events.status` se limita únicamente por el tipo `ENUM`; no tiene un `CHECK` adicional como otras tablas.

**Índices:** `PRIMARY (id)`, índice de la FK `created_by`.

---

## 16. `event_registrations`

Inscripciones de usuarios en eventos. Tabla intermedia N:M entre `users` y `events` con atributos propios.

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_event_registrations_id` | Identificador de la inscripción. |
| event_id | BIGINT UNSIGNED | FK | No | `nn_event_registrations_event_id`, `fk_event_registrations_event_id` → `events(id)` ON UPDATE CASCADE ON DELETE CASCADE | Evento. |
| user_id | BIGINT UNSIGNED | FK | No | `nn_event_registrations_user_id`, `fk_event_registrations_user_id` → `users(id)` ON UPDATE CASCADE ON DELETE CASCADE | Usuario inscrito. |
| registration_date | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha de la inscripción. |
| status | ENUM('CONFIRMED','WAITLIST','CANCELLED','ATTENDED','NO_SHOW') | — | No | DEFAULT 'CONFIRMED', `nn_event_registrations_status`, `chk_event_registrations_status` | Estado de la inscripción. |
| payment_status | ENUM('NOT_REQUIRED','PENDING','PAID','REFUNDED') | — | No | DEFAULT 'NOT_REQUIRED', `nn_event_registrations_payment_status`, `chk_event_registrations_payment` | Estado del pago de la inscripción. |

**Restricciones de tabla:** `uk_event_registrations_event_user` UNIQUE `(event_id, user_id)`. Evita inscripciones duplicadas y es el índice al que apunta la clave foránea compuesta de `event_results`.

**Índices:** `PRIMARY (id)`, `uk_event_registrations_event_user (event_id, user_id)`, índice de la FK `user_id`.

---

## 17. `event_results`

Resultados de los participantes de un evento (posición, puntos y premio).

| Campo | Tipo de dato | Clave | Nulo | Restricciones | Descripción |
|---|---|---|---|---|---|
| id | BIGINT UNSIGNED AUTO_INCREMENT | PK | No | `pk_event_results_id` | Identificador del resultado. |
| event_id | BIGINT UNSIGNED | FK | No | `nn_event_results_event_id`, parte de `fk_event_results_registration` | Evento. Forma la FK compuesta con `user_id`. |
| user_id | BIGINT UNSIGNED | FK | No | `nn_event_results_user_id`, parte de `fk_event_results_registration` | Participante. Forma la FK compuesta con `event_id`. |
| position | INT UNSIGNED | — | No | `nn_event_results_position`, `chk_event_results_position` (> 0) | Puesto obtenido. |
| points | DECIMAL(8,2) | — | No | DEFAULT 0.00, `nn_event_results_points`, `chk_event_results_points` (>= 0) | Puntos obtenidos. |
| prize | VARCHAR(180) | — | Sí | — | Premio obtenido. |
| notes | TEXT | — | Sí | — | Observaciones. |
| created_at | TIMESTAMP | — | Sí | DEFAULT CURRENT_TIMESTAMP | Fecha de creación. |

**Clave foránea compuesta:** `fk_event_results_registration` `(event_id, user_id)` → `event_registrations(event_id, user_id)` ON UPDATE CASCADE ON DELETE CASCADE. Un resultado solo puede existir para un usuario que esté inscrito en ese evento. La tabla no tiene una FK independiente hacia `users` ni hacia `events`.

**Restricciones de tabla:**
- `uk_event_results_event_user` UNIQUE `(event_id, user_id)`: un resultado por participante y evento.
- `uk_event_results_event_position` UNIQUE `(event_id, position)`: no hay dos participantes con el mismo puesto en un evento.

**Índices:** `PRIMARY (id)`, `uk_event_results_event_user (event_id, user_id)`, `uk_event_results_event_position (event_id, position)`.

---

## Verificación de cobertura

| Elemento | Cantidad en el SQL | Documentado |
|---|---|---|
| Tablas | 17 | 17 |
| Claves foráneas | 23 | 23 |
| Columnas generadas | 3 (`default_user_id`, `main_product_id`, `active_user_id`) | 3 |
| Campos UUID | 0 | No aplica |