# HOLOKAI · Diseño de la base de datos

## 1. Introducción

La base de datos de HOLOKAI centraliza la información necesaria para el funcionamiento de la tienda de cartas coleccionables y su apartado de eventos. Su diseño contempla usuarios, direcciones, catálogo, compras, promociones, inventario y torneos o actividades.

El esquema se denomina `holokai` y está diseñado para MySQL 8.0 o superior. Esta versión se deduce del uso de la colación `utf8mb4_0900_ai_ci`; debe comprobarse con la versión concreta del servidor donde se ejecute el script.

## 2. Configuración general

| Elemento | Configuración |
|---|---|
| Base de datos | `holokai` |
| SGBD previsto | MySQL 8.0 o superior |
| Motor de almacenamiento | InnoDB |
| Juego de caracteres | `utf8mb4` |
| Colación | `utf8mb4_0900_ai_ci` |
| Número de tablas | 17 |
| Claves foráneas | 23 |
| Columnas generadas | 3 |

InnoDB permite definir claves foráneas y aplicar acciones de integridad referencial. `utf8mb4` permite almacenar caracteres Unicode, incluidos símbolos y caracteres especiales.

## 3. Organización por módulos

| Módulo | Tablas | Finalidad |
|---|---|---|
| Usuarios | `users`, `addresses` | Cuentas de clientes y administradores y sus direcciones. |
| Catálogo | `categories`, `products`, `product_images` | Organización y descripción de los productos TCG. |
| Compra | `carts`, `cart_items`, `favorites`, `orders`, `order_items`, `payments` | Carritos, favoritos, pedidos y pagos. |
| Promociones | `coupons`, `coupon_redemptions` | Definición y registro de uso de cupones. |
| Inventario | `stock_movements` | Histórico de movimientos de existencias. |
| Eventos | `events`, `event_registrations`, `event_results` | Eventos, participantes y resultados. |

## 4. Convenciones de diseño

### 4.1. Identificadores

La mayoría de las tablas utilizan una clave primaria `id` de tipo `BIGINT UNSIGNED AUTO_INCREMENT`. La tabla `favorites` utiliza una clave primaria compuesta por `user_id` y `product_id`, ya que la combinación identifica de forma única el favorito de un usuario.

El script no define identificadores UUID. Las relaciones se realizan mediante claves numéricas.

### 4.2. Nombres de restricciones

Las restricciones siguen prefijos que permiten identificar su finalidad:

| Prefijo | Significado |
|---|---|
| `pk_` | Clave primaria (`PRIMARY KEY`). |
| `fk_` | Clave foránea (`FOREIGN KEY`). |
| `uk_` | Restricción de unicidad (`UNIQUE`). |
| `chk_` | Restricción de comprobación (`CHECK`). |
| `nn_` | Comprobación de obligatoriedad mediante `CHECK (campo IS NOT NULL)`. |

En el script, la obligatoriedad se expresa mediante restricciones `nn_` y no mediante la cláusula `NOT NULL`. Por tanto, al revisar o modificar el esquema es importante mantener esta convención o migrar conscientemente las columnas a `NOT NULL`.

### 4.3. Tipos de datos

- `BIGINT UNSIGNED`: identificadores numéricos sin signo.
- `INT UNSIGNED`: cantidades y posiciones no negativas.
- `VARCHAR`: textos de longitud limitada.
- `TEXT`: textos de mayor longitud.
- `DECIMAL`: importes y valores numéricos con precisión decimal.
- `BOOLEAN`: valores verdadero/falso.
- `ENUM`: conjunto limitado de estados o tipos.
- `DATE`, `DATETIME` y `TIMESTAMP`: fechas y marcas temporales.

## 5. Claves primarias y relaciones

Las claves primarias identifican de forma única cada registro. Las claves foráneas conectan las tablas y evitan referencias a registros inexistentes.

Las 23 claves foráneas del esquema son:

| Tabla hija | Campo(s) | Tabla referenciada | Acción al eliminar |
|---|---|---|---|
| `addresses` | `user_id` | `users(id)` | CASCADE |
| `categories` | `parent_id` | `categories(id)` | SET NULL |
| `products` | `category_id` | `categories(id)` | RESTRICT |
| `product_images` | `product_id` | `products(id)` | CASCADE |
| `carts` | `user_id` | `users(id)` | CASCADE |
| `cart_items` | `cart_id` | `carts(id)` | CASCADE |
| `cart_items` | `product_id` | `products(id)` | RESTRICT |
| `favorites` | `user_id` | `users(id)` | CASCADE |
| `favorites` | `product_id` | `products(id)` | CASCADE |
| `orders` | `user_id` | `users(id)` | RESTRICT |
| `orders` | `coupon_id` | `coupons(id)` | SET NULL |
| `order_items` | `order_id` | `orders(id)` | CASCADE |
| `order_items` | `product_id` | `products(id)` | RESTRICT |
| `payments` | `order_id` | `orders(id)` | RESTRICT |
| `stock_movements` | `product_id` | `products(id)` | RESTRICT |
| `stock_movements` | `user_id` | `users(id)` | SET NULL |
| `coupon_redemptions` | `coupon_id` | `coupons(id)` | RESTRICT |
| `coupon_redemptions` | `user_id` | `users(id)` | RESTRICT |
| `coupon_redemptions` | `order_id` | `orders(id)` | RESTRICT |
| `events` | `created_by` | `users(id)` | RESTRICT |
| `event_registrations` | `event_id` | `events(id)` | CASCADE |
| `event_registrations` | `user_id` | `users(id)` | CASCADE |
| `event_results` | `(event_id, user_id)` | `event_registrations(event_id, user_id)` | CASCADE |

Todas las claves foráneas aplican `ON UPDATE CASCADE` según el diseño documentado.

### 5.1. Acciones referenciales

- `CASCADE`: al eliminar el registro padre, se eliminan también los registros dependientes.
- `RESTRICT`: impide eliminar el registro padre mientras existan registros relacionados.
- `SET NULL`: conserva el registro dependiente y establece su clave foránea a `NULL`.

## 6. Restricciones de unicidad

Las restricciones `UNIQUE` evitan duplicidades en datos que deben ser únicos:

- `users.email`: no pueden existir dos cuentas con el mismo correo.
- `categories.name`: el nombre de categoría es único.
- `products.sku`: el SKU identifica de forma única un producto.
- `coupons.code`: el código del cupón no se puede repetir.
- `orders.order_number`: el número de pedido es único.
- `payments.transaction_reference`: la referencia de transacción, cuando se informa, no se puede repetir.
- `cart_items(cart_id, product_id)`: un producto aparece una sola vez por carrito.
- `favorites(user_id, product_id)`: un usuario no puede guardar dos veces el mismo producto.
- `coupon_redemptions(coupon_id, user_id)`: un usuario solo puede canjear una vez un mismo cupón.
- `coupon_redemptions.order_id`: un pedido puede tener como máximo un registro de canje.
- `event_registrations(event_id, user_id)`: un usuario solo puede inscribirse una vez en un evento.
- `event_results(event_id, user_id)`: solo puede existir un resultado por participante y evento.
- `event_results(event_id, position)`: no se puede repetir una posición dentro del mismo evento.

## 7. Columnas generadas y unicidad condicional

El esquema utiliza tres columnas generadas almacenadas. Su valor se calcula automáticamente y no debe introducirse manualmente.

### 7.1. Dirección predeterminada

`addresses.default_user_id` contiene el identificador del usuario cuando `is_default = TRUE`; en caso contrario, contiene `NULL`. La restricción `uk_addresses_one_default` impide que un usuario tenga más de una dirección predeterminada.

### 7.2. Imagen principal

`product_images.main_product_id` contiene el identificador del producto cuando `is_main = TRUE`; en caso contrario, contiene `NULL`. La restricción `uk_product_images_main` garantiza como máximo una imagen principal por producto.

### 7.3. Carrito activo

`carts.active_user_id` contiene el identificador del usuario cuando el carrito tiene estado `ACTIVE`; en caso contrario, contiene `NULL`. La restricción `uk_carts_active_user` garantiza como máximo un carrito activo por usuario.

## 8. Restricciones CHECK y reglas de integridad

Entre las comprobaciones definidas en el esquema se encuentran:

- Importes y cantidades no negativos cuando corresponde.
- Cantidades de líneas de carrito y pedido superiores a cero.
- Valores de descuento válidos y porcentaje no superior a 100.
- Fecha final de cupón posterior a la inicial cuando ambas están informadas.
- Uso de cupones no superior al máximo configurado cuando existe un límite.
- Coherencia entre subtotal, descuento, gastos de envío y total del pedido.
- Coherencia entre precio unitario, cantidad y subtotal de una línea de pedido.
- Posición de resultado superior a cero y puntos no negativos.

Los nombres concretos y las expresiones de cada restricción se deben conservar según el script SQL definitivo.

## 9. Estados y enumeraciones

El esquema utiliza valores `ENUM` para limitar estados y tipos. Entre los conjuntos documentados se encuentran:

| Tabla / campo | Valores |
|---|---|
| `users.role` | `CUSTOMER`, `ADMIN` |
| `users.status` | `ACTIVE`, `INACTIVE`, `BLOCKED` |
| `products.status` | `ACTIVE`, `INACTIVE`, `OUT_OF_STOCK` |
| `carts.status` | `ACTIVE`, `CONVERTED`, `ABANDONED` |
| `orders.status` | `PENDING`, `CONFIRMED`, `PREPARING`, `SHIPPED`, `DELIVERED`, `CANCELLED` |
| `payments.payment_method` | `CARD`, `PAYPAL`, `SIMULATED` |
| `payments.status` | `PENDING`, `APPROVED`, `REJECTED`, `REFUNDED` |
| `coupons.discount_type` | `PERCENTAGE`, `FIXED` |
| `events.status` | `DRAFT`, `PUBLISHED`, `FULL`, `CANCELLED`, `COMPLETED` |
| `event_registrations.status` | `CONFIRMED`, `WAITLIST`, `CANCELLED`, `ATTENDED`, `NO_SHOW` |
| `event_registrations.payment_status` | `NOT_REQUIRED`, `PENDING`, `PAID`, `REFUNDED` |

También se contempla el método `SIMULATED` para representar pagos simulados. No debe interpretarse como una integración real con una entidad bancaria o pasarela de pago.

## 10. Decisiones de diseño relevantes

### 10.1. Datos históricos de los pedidos

La tabla `orders` almacena una copia de los datos de envío y de los importes aplicados en el momento de la compra. Por su parte, `order_items` conserva el nombre, SKU y precio unitario del producto. Así, los cambios posteriores en el perfil, la dirección o el catálogo no alteran la información histórica del pedido.

### 10.2. Relación entre resultados e inscripciones

`event_results` utiliza una clave foránea compuesta `(event_id, user_id)` que referencia la combinación única de `event_registrations`. Esto garantiza que el resultado corresponda a un participante inscrito en ese evento.

### 10.3. Ausencia de automatismos mediante triggers

El esquema no define triggers, procedimientos almacenados ni vistas. Por ello, operaciones como actualizar el stock después de una compra o incrementar `coupons.used_count` deben coordinarse desde el backend, preferiblemente mediante transacciones.

## 11. Índices

Las claves primarias, restricciones `UNIQUE` y claves foráneas generan los índices necesarios según las reglas de MySQL/InnoDB. El script documentado no contiene sentencias `CREATE INDEX` explícitas adicionales.

## 12. Observaciones técnicas y aspectos que deben verificarse

- La versión exacta de MySQL debe comprobarse en el entorno de ejecución.
- Las restricciones `CHECK` se aplican realmente en versiones modernas de MySQL; conviene validar el script contra la versión concreta utilizada.
- Las columnas de clave foránea que se establecen a `NULL` mediante `ON DELETE SET NULL` deben admitir valores nulos. Esto debe comprobarse en el SQL, especialmente si se utilizan restricciones `nn_` basadas en `CHECK`.
- `payments.order_id` no es único, por lo que el modelo permite varios registros de pago para un mismo pedido.
- El esquema no incorpora una restricción `UNIQUE` sobre `(order_id, product_id)` en `order_items`.
- El control de permisos —por ejemplo, que solo un administrador pueda crear eventos— debe aplicarse en el backend; la FK `events.created_by` únicamente comprueba que exista el usuario.
- No hay triggers que actualicen automáticamente el inventario o el contador de usos de cupones.

## 13. Documentación relacionada

- `spec.md`: alcance y requisitos del sistema.
- `data-dictionary.md`: descripción detallada de las 17 tablas y sus columnas.
- `data-model.md`: diagrama entidad-relación y cardinalidades.
- `api.md`: propuesta de comunicación entre las aplicaciones y el backend.
