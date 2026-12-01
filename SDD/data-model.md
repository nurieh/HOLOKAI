# HOLOKAI · Modelo de datos

> Fuente: script SQL definitivo de la base de datos `holokai`.
> Documentos relacionados: [`database.md`](database.md) (organización y restricciones) y [`data-dictionary.md`](data-dictionary.md) (todos los campos).

## 1. Introducción

Este documento muestra cómo se relacionan entre sí las 17 tablas de HOLOKAI. Las relaciones salen de las 23 claves foráneas del SQL y de las restricciones `UNIQUE` que acotan su cardinalidad. Para no duplicar información, los campos completos de cada tabla están en [`data-dictionary.md`](data-dictionary.md).

## 2. Diagrama entidad-relación

Para que el diagrama sea legible, cada entidad muestra solo sus claves (`PK`, `FK`) y los campos únicos que definen la cardinalidad (`UK`). Los campos restantes están en el diccionario de datos.

```mermaid
erDiagram
    %% usuarios y direcciones
    users ||--o{ addresses : "tiene"

    %% catalogo
    categories |o--o{ categories : "es padre de"
    categories ||--o{ products : "clasifica"
    products ||--o{ product_images : "tiene"

    %% carrito y favoritos
    users ||--o{ carts : "posee"
    carts ||--o{ cart_items : "contiene"
    products ||--o{ cart_items : "aparece en"
    users ||--o{ favorites : "marca"
    products ||--o{ favorites : "es marcado en"

    %% pedidos y pagos
    users ||--o{ orders : "realiza"
    coupons |o--o{ orders : "se aplica en"
    orders ||--o{ order_items : "contiene"
    products ||--o{ order_items : "se vende en"
    orders ||--o{ payments : "se paga con"

    %% cupones
    coupons ||--o{ coupon_redemptions : "se canjea en"
    users ||--o{ coupon_redemptions : "canjea"
    orders ||--o| coupon_redemptions : "registra"

    %% inventario
    products ||--o{ stock_movements : "registra"
    users |o--o{ stock_movements : "realiza"

    %% eventos
    users ||--o{ events : "crea"
    events ||--o{ event_registrations : "recibe"
    users ||--o{ event_registrations : "se inscribe"
    event_registrations ||--o| event_results : "genera"

    users {
        BIGINT id PK
        VARCHAR email UK
    }
    addresses {
        BIGINT id PK
        BIGINT user_id FK
        BIGINT default_user_id UK "generada"
    }
    categories {
        BIGINT id PK
        BIGINT parent_id FK
        VARCHAR name UK
    }
    products {
        BIGINT id PK
        BIGINT category_id FK
        VARCHAR sku UK
    }
    product_images {
        BIGINT id PK
        BIGINT product_id FK
        BIGINT main_product_id UK "generada"
    }
    carts {
        BIGINT id PK
        BIGINT user_id FK
        BIGINT active_user_id UK "generada"
    }
    cart_items {
        BIGINT id PK
        BIGINT cart_id FK
        BIGINT product_id FK
    }
    favorites {
        BIGINT user_id PK, FK
        BIGINT product_id PK, FK
    }
    coupons {
        BIGINT id PK
        VARCHAR code UK
    }
    orders {
        BIGINT id PK
        VARCHAR order_number UK
        BIGINT user_id FK
        BIGINT coupon_id FK
    }
    order_items {
        BIGINT id PK
        BIGINT order_id FK
        BIGINT product_id FK
    }
    payments {
        BIGINT id PK
        BIGINT order_id FK
        VARCHAR transaction_reference UK
    }
    stock_movements {
        BIGINT id PK
        BIGINT product_id FK
        BIGINT user_id FK
    }
    coupon_redemptions {
        BIGINT id PK
        BIGINT coupon_id FK
        BIGINT user_id FK
        BIGINT order_id FK
    }
    events {
        BIGINT id PK
        BIGINT created_by FK
    }
    event_registrations {
        BIGINT id PK
        BIGINT event_id FK
        BIGINT user_id FK
    }
    event_results {
        BIGINT id PK
        BIGINT event_id FK
        BIGINT user_id FK
    }
```

**Cómo leer las relaciones:** `||` exactamente uno, `|o` cero o uno, `o{` cero o muchos. El lado «uno» es siempre la tabla referenciada por la clave foránea. Un lado `|o` indica que la clave foránea admite `NULL`.

**Nota sobre `event_results`.** Su clave foránea es compuesta, `(event_id, user_id)` hacia `event_registrations(event_id, user_id)`. En el diagrama se representa con una sola relación `event_registrations ||--o| event_results`. Esta tabla no tiene FK directa a `users` ni a `events`.

## 3. Entidades principales

| Entidad | Módulo | Papel en el modelo |
|---|---|---|
| `users` | Usuarios | Entidad central: clientes y administradores. Casi todas las demás dependen de ella. |
| `addresses` | Usuarios | Direcciones de envío de un usuario. |
| `categories` | Catálogo | Clasificación jerárquica de productos. |
| `products` | Catálogo | Producto vendible; relaciona catálogo, carrito, pedidos e inventario. |
| `product_images` | Catálogo | Galería de imágenes de un producto. |
| `carts` | Compra | Carrito de un usuario. |
| `cart_items` | Compra | Líneas del carrito (tabla intermedia carrito-producto). |
| `favorites` | Compra | Favoritos (tabla intermedia usuario-producto). |
| `orders` | Compra | Pedido confirmado, con copia de dirección e importes. |
| `order_items` | Compra | Líneas del pedido (tabla intermedia pedido-producto). |
| `payments` | Compra | Pagos de un pedido. |
| `coupons` | Promociones | Definición de cupones. |
| `coupon_redemptions` | Promociones | Canje de un cupón por un usuario en un pedido. |
| `stock_movements` | Inventario | Histórico de movimientos de stock. |
| `events` | Eventos | Eventos de la tienda. |
| `event_registrations` | Eventos | Inscripción de un usuario en un evento. |
| `event_results` | Eventos | Resultado de una inscripción. |

## 4. Relaciones entre entidades

### 4.1. Relaciones 1:N

Cada fila es una clave foránea. El lado «1» es la tabla padre y el lado «N» la tabla que contiene la FK.

| Padre (1) | Hija (N) | Clave foránea | Participación del lado hijo |
|---|---|---|---|
| `users` | `addresses` | `addresses.user_id` | Obligatoria |
| `categories` | `categories` | `categories.parent_id` | Opcional (autorreferencia) |
| `categories` | `products` | `products.category_id` | Obligatoria |
| `products` | `product_images` | `product_images.product_id` | Obligatoria |
| `users` | `carts` | `carts.user_id` | Obligatoria |
| `carts` | `cart_items` | `cart_items.cart_id` | Obligatoria |
| `products` | `cart_items` | `cart_items.product_id` | Obligatoria |
| `users` | `orders` | `orders.user_id` | Obligatoria |
| `coupons` | `orders` | `orders.coupon_id` | Opcional |
| `orders` | `order_items` | `order_items.order_id` | Obligatoria |
| `products` | `order_items` | `order_items.product_id` | Obligatoria |
| `orders` | `payments` | `payments.order_id` | Obligatoria |
| `products` | `stock_movements` | `stock_movements.product_id` | Obligatoria |
| `users` | `stock_movements` | `stock_movements.user_id` | Opcional |
| `users` | `events` | `events.created_by` | Obligatoria |
| `events` | `event_registrations` | `event_registrations.event_id` | Obligatoria |
| `users` | `event_registrations` | `event_registrations.user_id` | Obligatoria |

### 4.2. Relaciones 1:1 (o 1:0..1)

No hay ninguna relación 1:1 declarada como tal con una clave foránea única, pero estas restricciones `UNIQUE` hacen que la relación sea como máximo uno a uno:

| Relación | Mecanismo | Significado |
|---|---|---|
| `orders` – `coupon_redemptions` | `uk_coupon_redemptions_order` sobre `order_id` | Un pedido tiene como máximo un canje de cupón. |
| `event_registrations` – `event_results` | `uk_event_results_event_user` sobre `(event_id, user_id)` | Una inscripción tiene como máximo un resultado. |

Además, hay tres restricciones de unicidad condicional que no son relaciones entre tablas, sino reglas dentro de una relación 1:N:

| Tabla | Regla | Mecanismo |
|---|---|---|
| `addresses` | Una dirección predeterminada por usuario | `default_user_id` + `uk_addresses_one_default` |
| `product_images` | Una imagen principal por producto | `main_product_id` + `uk_product_images_main` |
| `carts` | Un carrito activo por usuario | `active_user_id` + `uk_carts_active_user` |

### 4.3. Relaciones N:M y tablas intermedias

| Relación N:M | Tabla intermedia | Clave de la tabla intermedia | Atributos propios |
|---|---|---|---|
| `users` – `products` (favoritos) | `favorites` | PK compuesta `(user_id, product_id)` | `created_at` |
| `carts` – `products` | `cart_items` | PK `id` + `uk_cart_items_cart_product (cart_id, product_id)` | `quantity`, `created_at` |
| `orders` – `products` | `order_items` | PK `id` (sin `UNIQUE` sobre `(order_id, product_id)`) | `product_name`, `product_sku`, `unit_price`, `quantity`, `subtotal` |
| `users` – `events` (inscripción) | `event_registrations` | PK `id` + `uk_event_registrations_event_user (event_id, user_id)` | `registration_date`, `status`, `payment_status` |
| `users` – `coupons` (canje) | `coupon_redemptions` | PK `id` + `uk_coupon_redemptions_coupon_user (coupon_id, user_id)` | `order_id`, `discount_applied`, `redeemed_at` |

`stock_movements` también conecta `products` y `users`, pero funciona como histórico (un registro por movimiento) y no como relación N:M con restricciones de unicidad.

## 5. Cardinalidades

| Relación | Cardinalidad | Lectura |
|---|---|---|
| `users` → `addresses` | 1 : N | Un usuario tiene cero o más direcciones; cada dirección es de un único usuario. |
| `categories` → `categories` | 1 : N (opcional) | Una categoría puede tener varias subcategorías; la categoría padre es opcional. |
| `categories` → `products` | 1 : N | Una categoría agrupa cero o más productos; cada producto tiene una categoría. |
| `products` → `product_images` | 1 : N | Un producto tiene cero o más imágenes, una de ellas principal como máximo. |
| `users` → `carts` | 1 : N | Un usuario puede tener varios carritos, pero solo uno `ACTIVE`. |
| `carts` → `cart_items` | 1 : N | Un carrito tiene cero o más líneas. |
| `products` → `cart_items` | 1 : N | Un producto puede estar en muchos carritos. |
| `users` ↔ `products` (`favorites`) | N : M | Un usuario marca muchos productos y un producto es marcado por muchos usuarios. |
| `users` → `orders` | 1 : N | Un usuario realiza cero o más pedidos. |
| `coupons` → `orders` | 1 : N (opcional) | Un cupón puede aplicarse en varios pedidos; un pedido puede no tener cupón. |
| `orders` → `order_items` | 1 : N | Un pedido tiene una o más líneas (el SQL no obliga a que exista al menos una). |
| `products` → `order_items` | 1 : N | Un producto aparece en muchas líneas de pedido. |
| `orders` → `payments` | 1 : N | Un pedido puede tener varios pagos; `payments.order_id` no es único. |
| `coupons` → `coupon_redemptions` | 1 : N | Un cupón se canjea muchas veces, una por usuario. |
| `users` → `coupon_redemptions` | 1 : N | Un usuario puede canjear varios cupones distintos. |
| `orders` → `coupon_redemptions` | 1 : 0..1 | Un pedido tiene como máximo un canje. |
| `products` → `stock_movements` | 1 : N | Un producto acumula muchos movimientos. |
| `users` → `stock_movements` | 1 : N (opcional) | Un usuario puede registrar muchos movimientos; el usuario del movimiento es opcional. |
| `users` → `events` | 1 : N | Un usuario administrador crea cero o más eventos. |
| `events` → `event_registrations` | 1 : N | Un evento tiene cero o más inscripciones. |
| `users` → `event_registrations` | 1 : N | Un usuario se inscribe en cero o más eventos, una vez en cada uno. |
| `event_registrations` → `event_results` | 1 : 0..1 | Una inscripción tiene como máximo un resultado. |

Que `events.created_by` deba ser un administrador no lo impone el SQL: la columna solo referencia `users(id)`. Esa regla, si existe, depende del backend (**pendiente de confirmar**).

## 6. Integridad referencial

El resumen por tipo de acción es el siguiente. El detalle completo, clave foránea por clave foránea, está en [`database.md`](database.md#5-relaciones-entre-entidades).

| Acción `ON DELETE` | Relaciones |
|---|---|
| `CASCADE` | `users`→`addresses`, `users`→`carts`, `carts`→`cart_items`, `users`→`favorites`, `products`→`favorites`, `products`→`product_images`, `orders`→`order_items`, `events`→`event_registrations`, `users`→`event_registrations`, `event_registrations`→`event_results` |
| `RESTRICT` | `categories`→`products`, `products`→`cart_items`, `users`→`orders`, `products`→`order_items`, `orders`→`payments`, `products`→`stock_movements`, `coupons`/`users`/`orders`→`coupon_redemptions`, `users`→`events` |
| `SET NULL` | `categories.parent_id`, `orders.coupon_id`, `stock_movements.user_id` |

`ON UPDATE CASCADE` se aplica en todas las claves foráneas.

## 7. Conclusión

El modelo se organiza alrededor de `users` y `products`. Del primero cuelgan carritos, pedidos, favoritos, inscripciones a eventos y canjes de cupones; del segundo, imágenes, líneas de carrito y de pedido y movimientos de stock. Los pedidos guardan una copia de los datos de envío y de los precios, de modo que el histórico no cambia aunque se modifique el catálogo o las direcciones.

Las reglas más importantes que impone la propia base de datos son: un único carrito activo por usuario, una dirección predeterminada por usuario, una imagen principal por producto, un canje por cupón y usuario, una inscripción por usuario y evento, y la coherencia de importes en `orders` y `order_items`.

### Puntos pendientes de confirmar

- **Cobertura de la API.** La existencia de las 17 tablas no implica que haya un endpoint independiente para cada una. La lista de routers registrados en `main.py` y las operaciones disponibles deben comprobarse directamente en el backend. En particular, hay que verificar si las operaciones de `carts`/`cart_items`, `favorites`, `coupons`/`coupon_redemptions`, `stock_movements`, `event_registrations` y `event_results` están implementadas dentro de otros routers o siguen pendientes. Hasta realizar esa comprobación, `api.md` debe tratar las rutas no verificadas como propuestas, no como endpoints implementados.
- **Reglas que dependen del backend.** Actualización de `products.stock` y de `coupons.used_count`, y relación entre `payments.amount` y `orders.total`. El SQL no incluye triggers que las apliquen.
- **Ejecución del script.** Ver el anexo A de [`database.md`](database.md#anexo-a-observaciones-sobre-el-script-sql) sobre las restricciones `CHECK` en columnas de claves foráneas.