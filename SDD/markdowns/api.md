# HOLOKAI · Diseño de la API REST

## 1. Introducción

La API REST de HOLOKAI constituye la capa de comunicación entre las aplicaciones del proyecto y la base de datos MySQL. Su función es recibir solicitudes, validar los datos, aplicar las reglas de negocio, consultar o modificar la información y devolver respuestas en formato JSON.

La API está planteada para dar servicio tanto a la aplicación de cliente como a la aplicación de administración. Los permisos de cada operación deberán depender del usuario autenticado y de su rol (`CUSTOMER` o `ADMIN`).

> **Estado de este documento:** propuesta de diseño. Los recursos y ejemplos se han elaborado a partir del modelo de datos y de las funcionalidades previstas para HOLOKAI. Sin el código del backend no se puede afirmar que estas rutas estén implementadas ni que sus nombres coincidan con los endpoints reales.

## 2. Objetivos

- Centralizar el acceso a los datos de HOLOKAI.
- Evitar que las aplicaciones accedan directamente a la base de datos.
- Exponer operaciones organizadas por recursos.
- Utilizar HTTP para las operaciones y JSON para intercambiar información.
- Validar los datos recibidos antes de almacenarlos.
- Aplicar las reglas de negocio y los permisos correspondientes.
- Devolver códigos HTTP adecuados para indicar el resultado de cada solicitud.

## 3. Tecnologías y formato de comunicación

El diseño sigue el estilo REST y utiliza los métodos HTTP habituales:

| Método | Uso habitual |
|---|---|
| `GET` | Consultar recursos. |
| `POST` | Crear recursos o ejecutar una operación. |
| `PUT` | Sustituir o actualizar un recurso completo. |
| `PATCH` | Modificar parcialmente un recurso. |
| `DELETE` | Eliminar un recurso. |

Las peticiones y respuestas con contenido utilizarán `application/json`. La estructura concreta del backend y el framework utilizado deben confirmarse en el código del proyecto.

## 4. Convenciones generales

### 4.1. URL base

Para los ejemplos se utiliza la siguiente URL ficticia:

```text
https://api.holokai.local/api/v1
```

Debe sustituirse por la dirección y el prefijo configurados en el entorno real.

### 4.2. Identificadores

Los recursos utilizan identificadores numéricos, coherentes con las claves `BIGINT UNSIGNED` de la base de datos. En los ejemplos se muestran números pequeños por legibilidad.

### 4.3. Respuestas JSON

Las respuestas deben mantener una estructura coherente. Como convención propuesta, las respuestas correctas pueden devolver el recurso solicitado y los errores pueden incluir un código y un mensaje explicativo.

Ejemplo de respuesta correcta:

```json
{
  "id": 12,
  "name": "Sobre de cartas TCG",
  "price": 4.99,
  "stock": 25,
  "status": "ACTIVE"
}
```

Ejemplo de respuesta de error:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Los datos enviados no son válidos"
  }
}
```

Estas estructuras son ejemplos de diseño, no respuestas capturadas de una API en ejecución.

## 5. Recursos y endpoints propuestos

Los siguientes endpoints se agrupan por módulo. Se incluyen operaciones coherentes con las tablas de la base de datos. Su implementación debe comprobarse en el backend.

### 5.1. Autenticación y usuarios

| Método | Endpoint propuesto | Descripción |
|---|---|---|
| `POST` | `/auth/register` | Registrar una cuenta de cliente. |
| `POST` | `/auth/login` | Iniciar sesión con las credenciales. |
| `GET` | `/users/me` | Consultar los datos del usuario autenticado. |
| `PATCH` | `/users/me` | Modificar los datos del perfil. |
| `GET` | `/users` | Consultar usuarios; operación de administración. |
| `GET` | `/users/{user_id}` | Consultar un usuario concreto; requiere permisos. |
| `PATCH` | `/users/{user_id}/status` | Cambiar el estado de una cuenta; requiere permisos. |

Ejemplo de registro (`POST /auth/register`):

```json
{
  "first_name": "Alex",
  "last_name": "Garcia",
  "email": "alex@example.com",
  "password": "ExamplePassword123",
  "phone": "600123123"
}
```

La contraseña se recibiría para procesarla en el backend y almacenar únicamente su hash en `users.password_hash`. El campo `role` no debería poder establecerse libremente por un cliente durante el registro; el valor inicial previsto es `CUSTOMER`.

Ejemplo de respuesta propuesta (`201 Created`):

```json
{
  "id": 12,
  "first_name": "Alex",
  "last_name": "Garcia",
  "email": "alex@example.com",
  "role": "CUSTOMER",
  "status": "ACTIVE"
}
```

### 5.2. Direcciones

| Método | Endpoint propuesto | Descripción |
|---|---|---|
| `GET` | `/users/me/addresses` | Listar las direcciones del usuario. |
| `POST` | `/users/me/addresses` | Crear una dirección. |
| `GET` | `/users/me/addresses/{address_id}` | Consultar una dirección. |
| `PATCH` | `/users/me/addresses/{address_id}` | Modificar una dirección. |
| `DELETE` | `/users/me/addresses/{address_id}` | Eliminar una dirección. |

Ejemplo de creación (`POST /users/me/addresses`):

```json
{
  "recipient_name": "Alex Garcia",
  "phone": "600123123",
  "street": "Calle Mayor 10, 2º 1ª",
  "city": "Barcelona",
  "postal_code": "08001",
  "province": "Barcelona",
  "country": "España",
  "is_default": true
}
```

La API deberá comprobar que la dirección pertenece al usuario autenticado. La base de datos contempla una única dirección predeterminada por usuario.

### 5.3. Categorías

| Método | Endpoint propuesto | Descripción |
|---|---|---|
| `GET` | `/categories` | Listar categorías activas. |
| `GET` | `/categories/{category_id}` | Consultar una categoría. |
| `POST` | `/categories` | Crear una categoría; administración. |
| `PATCH` | `/categories/{category_id}` | Modificar una categoría; administración. |
| `DELETE` | `/categories/{category_id}` | Eliminar una categoría si las relaciones lo permiten. |

Ejemplo de creación (`POST /categories`):

```json
{
  "name": "Pokemon TCG",
  "description": "Productos y cartas de Pokemon TCG",
  "image_url": "https://example.com/categories/pokemon.jpg",
  "parent_id": null,
  "is_active": true
}
```

### 5.4. Productos e imágenes

| Método | Endpoint propuesto | Descripción |
|---|---|---|
| `GET` | `/products` | Listar productos del catálogo. |
| `GET` | `/products/{product_id}` | Consultar la ficha de un producto. |
| `POST` | `/products` | Crear un producto; administración. |
| `PATCH` | `/products/{product_id}` | Modificar un producto; administración. |
| `DELETE` | `/products/{product_id}` | Eliminar un producto si las relaciones lo permiten. |
| `GET` | `/products/{product_id}/images` | Listar imágenes del producto. |
| `POST` | `/products/{product_id}/images` | Añadir una imagen; administración. |
| `PATCH` | `/products/{product_id}/images/{image_id}` | Modificar posición o imagen principal. |
| `DELETE` | `/products/{product_id}/images/{image_id}` | Eliminar una imagen. |

Parámetros de consulta propuestos para `GET /products`:

| Parámetro | Uso |
|---|---|
| `category_id` | Filtrar por categoría. |
| `search` | Buscar por nombre o texto. |
| `status` | Filtrar por estado. |
| `is_featured` | Filtrar productos destacados. |
| `is_new` | Filtrar novedades. |
| `page` | Número de página. |
| `limit` | Número máximo de resultados. |

Ejemplo de creación (`POST /products`):

```json
{
  "category_id": 3,
  "name": "Sobre de expansión TCG",
  "sku": "TCG-BOOSTER-001",
  "description": "Sobre de cartas coleccionables",
  "price": 4.99,
  "stock": 30,
  "status": "ACTIVE",
  "is_featured": false,
  "is_new": true
}
```

La imagen principal deberá respetar la regla de una única imagen principal por producto.

### 5.5. Favoritos

| Método | Endpoint propuesto | Descripción |
|---|---|---|
| `GET` | `/users/me/favorites` | Consultar los favoritos del usuario. |
| `POST` | `/users/me/favorites` | Añadir un producto a favoritos. |
| `DELETE` | `/users/me/favorites/{product_id}` | Quitar un producto de favoritos. |

Ejemplo de alta (`POST /users/me/favorites`):

```json
{
  "product_id": 25
}
```

La combinación de usuario y producto debe ser única.

### 5.6. Carrito

| Método | Endpoint propuesto | Descripción |
|---|---|---|
| `GET` | `/users/me/cart` | Consultar el carrito activo. |
| `POST` | `/users/me/cart/items` | Añadir un producto al carrito. |
| `PATCH` | `/users/me/cart/items/{item_id}` | Modificar la cantidad de una línea. |
| `DELETE` | `/users/me/cart/items/{item_id}` | Eliminar una línea del carrito. |
| `DELETE` | `/users/me/cart/items` | Vaciar el carrito. |

Ejemplo de alta (`POST /users/me/cart/items`):

```json
{
  "product_id": 25,
  "quantity": 2
}
```

El backend deberá comprobar que el producto existe, está disponible y tiene stock suficiente. Si el producto ya está en el carrito, deberá actualizar la cantidad en lugar de crear una segunda línea.

### 5.7. Cupones y promociones

| Método | Endpoint propuesto | Descripción |
|---|---|---|
| `POST` | `/coupons/validate` | Comprobar si un código puede aplicarse a una compra. |
| `GET` | `/admin/coupons` | Listar cupones; administración. |
| `POST` | `/admin/coupons` | Crear un cupón; administración. |
| `PATCH` | `/admin/coupons/{coupon_id}` | Modificar un cupón; administración. |
| `DELETE` | `/admin/coupons/{coupon_id}` | Desactivar o eliminar un cupón según sus relaciones. |

Ejemplo de validación (`POST /coupons/validate`):

```json
{
  "code": "HOLOKAI10",
  "subtotal": 50.00
}
```

Ejemplo de respuesta propuesta:

```json
{
  "valid": true,
  "code": "HOLOKAI10",
  "discount_type": "PERCENTAGE",
  "discount_value": 10,
  "discount_amount": 5.00
}
```

El backend deberá comprobar la vigencia, el estado, el importe mínimo y el límite de usos. El cálculo de descuento debe realizarse en el servidor y no confiar en el importe enviado por el cliente.

### 5.8. Pedidos

| Método | Endpoint propuesto | Descripción |
|---|---|---|
| `POST` | `/orders` | Crear un pedido a partir del carrito. |
| `GET` | `/orders` | Listar los pedidos del usuario autenticado. |
| `GET` | `/orders/{order_id}` | Consultar el detalle de un pedido propio. |
| `GET` | `/admin/orders` | Consultar pedidos de todos los usuarios; administración. |
| `PATCH` | `/admin/orders/{order_id}/status` | Actualizar el estado del pedido; administración. |

Ejemplo de creación (`POST /orders`):

```json
{
  "address_id": 4,
  "coupon_code": "HOLOKAI10"
}
```

El servidor deberá obtener los productos y precios desde la base de datos, comprobar el stock, calcular subtotal, descuento, gastos de envío y total, y guardar una copia de los datos de envío. No debe aceptar como definitivos los precios o totales calculados por la aplicación cliente.

Ejemplo de respuesta propuesta (`201 Created`):

```json
{
  "id": 81,
  "order_number": "HK-2026-00081",
  "status": "PENDING",
  "subtotal": 50.00,
  "discount": 5.00,
  "shipping_cost": 3.99,
  "total": 48.99,
  "items": [
    {
      "product_id": 25,
      "product_name": "Sobre de expansión TCG",
      "product_sku": "TCG-BOOSTER-001",
      "unit_price": 4.99,
      "quantity": 2,
      "subtotal": 9.98
    }
  ]
}
```

Los importes y datos del ejemplo son ilustrativos. La creación del pedido, el descuento de stock, el registro de líneas y el canje del cupón deberían coordinarse en una transacción.

### 5.9. Pagos

| Método | Endpoint propuesto | Descripción |
|---|---|---|
| `POST` | `/orders/{order_id}/payments` | Registrar o iniciar un pago. |
| `GET` | `/orders/{order_id}/payments` | Consultar los pagos de un pedido. |
| `GET` | `/payments/{payment_id}` | Consultar un pago. |
| `PATCH` | `/admin/payments/{payment_id}/status` | Actualizar el estado del pago; administración. |

Ejemplo de solicitud (`POST /orders/{order_id}/payments`):

```json
{
  "payment_method": "SIMULATED"
}
```

El importe debe calcularlo el servidor a partir del pedido. La base de datos contempla `CARD`, `PAYPAL` y `SIMULATED`, pero el esquema por sí solo no demuestra que existan integraciones reales con proveedores de pago.

### 5.10. Inventario

| Método | Endpoint propuesto | Descripción |
|---|---|---|
| `GET` | `/admin/products/{product_id}/stock-movements` | Consultar movimientos de stock de un producto. |
| `POST` | `/admin/stock-movements` | Registrar un movimiento de inventario. |

Ejemplo orientativo de movimiento:

```json
{
  "product_id": 25,
  "movement_type": "IN",
  "quantity": 10,
  "reason": "Reposición de unidades"
}
```

**Importante:** los nombres y campos exactos de `stock_movements` deben ajustarse al diccionario de datos y al SQL definitivo. El ejemplo anterior es orientativo y no debe copiarse como contrato definitivo sin comprobar los valores reales de la tabla. El backend debe mantener coherentes el movimiento registrado y `products.stock`.

### 5.11. Eventos, inscripciones y resultados

| Método | Endpoint propuesto | Descripción |
|---|---|---|
| `GET` | `/events` | Listar eventos publicados. |
| `GET` | `/events/{event_id}` | Consultar un evento. |
| `POST` | `/admin/events` | Crear un evento; administración. |
| `PATCH` | `/admin/events/{event_id}` | Modificar un evento; administración. |
| `DELETE` | `/admin/events/{event_id}` | Cancelar o eliminar un evento según sus relaciones. |
| `POST` | `/events/{event_id}/registrations` | Inscribir al usuario autenticado. |
| `GET` | `/events/{event_id}/registrations` | Consultar participantes; permisos según rol. |
| `DELETE` | `/events/{event_id}/registrations/me` | Cancelar la inscripción propia. |
| `GET` | `/events/{event_id}/results` | Consultar resultados publicados. |
| `POST` | `/admin/events/{event_id}/results` | Registrar resultados; administración. |
| `PATCH` | `/admin/events/{event_id}/results/{result_id}` | Modificar un resultado; administración. |

Ejemplo de creación de evento (`POST /admin/events`):

```json
{
  "title": "Torneo TCG HOLOKAI",
  "description": "Torneo presencial de cartas coleccionables",
  "event_type": "TOURNAMENT",
  "game_name": "TCG",
  "location": "Barcelona",
  "event_date": "2026-12-20T10:00:00",
  "end_date": "2026-12-20T18:00:00",
  "max_participants": 32,
  "entry_fee": 5.00,
  "prize_description": "Premios para los primeros puestos"
}
```

Los campos del ejemplo deben contrastarse con los nombres y valores exactos de la tabla `events`. La inscripción deberá comprobar el estado del evento, su aforo y si el usuario ya está inscrito.

## 6. Códigos de respuesta HTTP

Los códigos siguientes son los que se recomienda utilizar en el diseño de la API:

| Código | Nombre | Cuándo utilizarlo |
|---|---|---|
| `200 OK` | Solicitud correcta | Consulta o actualización realizada correctamente. |
| `201 Created` | Recurso creado | Registro de un usuario, producto, pedido u otro recurso. |
| `204 No Content` | Sin contenido | Eliminación correcta sin cuerpo de respuesta. |
| `400 Bad Request` | Solicitud incorrecta | JSON mal formado o parámetros inválidos. |
| `401 Unauthorized` | No autenticado | No se han proporcionado credenciales válidas. |
| `403 Forbidden` | Prohibido | El usuario está autenticado, pero no tiene permisos. |
| `404 Not Found` | No encontrado | El recurso solicitado no existe o no es accesible. |
| `409 Conflict` | Conflicto | Duplicidad, estado incompatible o conflicto con una restricción. |
| `422 Unprocessable Entity` | Entidad no procesable | Los datos tienen formato correcto, pero no superan las validaciones. |
| `500 Internal Server Error` | Error interno | Error inesperado del servidor. |

La aplicación cliente debe interpretar el código HTTP y mostrar un mensaje adecuado, sin depender de textos internos o trazas del servidor.

## 7. Validaciones y seguridad

- Validar los campos obligatorios y los tipos de datos recibidos.
- Comprobar que los identificadores referenciados existen.
- No permitir que un cliente consulte o modifique datos privados de otro usuario.
- Restringir las operaciones administrativas a usuarios con rol `ADMIN`.
- Guardar contraseñas mediante hash seguro.
- No devolver nunca `password_hash` en las respuestas.
- Calcular precios, descuentos, gastos de envío y totales en el servidor.
- Comprobar el stock antes de confirmar una compra.
- Utilizar transacciones en operaciones que modifican varias tablas relacionadas.
- No exponer trazas, contraseñas ni información sensible en los mensajes de error.

El mecanismo concreto de autenticación —por ejemplo, token o sesión— debe documentarse cuando se disponga del código real.

## 8. Relación entre API y base de datos

| Recurso de API | Tablas relacionadas |
|---|---|
| Usuarios | `users` |
| Direcciones | `addresses` |
| Categorías | `categories` |
| Productos | `products`, `product_images` |
| Favoritos | `favorites`, `products` |
| Carrito | `carts`, `cart_items`, `products` |
| Cupones | `coupons`, `coupon_redemptions` |
| Pedidos | `orders`, `order_items` |
| Pagos | `payments` |
| Inventario | `stock_movements`, `products` |
| Eventos | `events` |
| Inscripciones | `event_registrations` |
| Resultados | `event_results`, `event_registrations` |

## 9. Consideraciones de implementación

El modelo de datos incluye tablas para carrito, favoritos, cupones, movimientos de stock, inscripciones y resultados. La existencia de estas tablas no garantiza que exista un endpoint para cada una.

Antes de considerar esta documentación como reflejo de una API implementada, se debe revisar el punto de entrada del backend y sus routers/controladores. Para cada endpoint real habrá que sustituir o confirmar:

- Método HTTP y ruta exacta.
- Parámetros de ruta y de consulta.
- Esquema JSON de entrada.
- Esquema JSON de salida.
- Códigos HTTP realmente devueltos.
- Requisitos de autenticación y permisos.
- Validaciones y errores específicos.

## 10. Documentación relacionada

- `spec.md`: requisitos y funcionalidades de HOLOKAI.
- `database.md`: estructura física y restricciones de la base de datos.
- `data-dictionary.md`: detalle de las columnas.
- `data-model.md`: relaciones y cardinalidades.
