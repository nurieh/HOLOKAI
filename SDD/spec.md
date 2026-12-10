# HOLOKAI · Especificación del sistema

## 1. Introducción

HOLOKAI es una plataforma de comercio electrónico especializada en cartas coleccionables y productos relacionados con el mundo de los juegos de cartas coleccionables (TCG). El proyecto contempla una aplicación orientada a los clientes y una aplicación de escritorio destinada a la administración de la tienda.

La solución se apoya en una API REST que permite la comunicación entre las aplicaciones y una base de datos MySQL. De esta manera, la información de usuarios, catálogo, compras, inventario, promociones y eventos se centraliza en un único sistema.

Este documento recoge la finalidad, el alcance, los actores, los requisitos y las principales reglas de negocio previstas para HOLOKAI. Cuando una funcionalidad no se puede confirmar únicamente a partir del modelo de datos, se identifica como comportamiento previsto o pendiente de validación.

## 2. Objetivos del proyecto

- Crear una plataforma especializada en la venta de cartas coleccionables y productos TCG.
- Permitir que los clientes consulten el catálogo y conozcan las características de los productos.
- Facilitar el proceso de compra mediante carrito, direcciones, pedidos y pagos.
- Ofrecer herramientas de administración para gestionar el catálogo, los usuarios, los pedidos y el inventario.
- Gestionar promociones mediante cupones de descuento.
- Incorporar un apartado de eventos para publicar torneos y actividades, gestionar inscripciones y registrar resultados.
- Mantener la información centralizada y coherente mediante una base de datos relacional.

## 3. Alcance

El sistema se organiza en los siguientes módulos funcionales:

### 3.1. Aplicación de cliente

La aplicación de cliente está destinada a las personas que utilizan HOLOKAI para consultar productos, realizar compras y participar en eventos.

Sus funcionalidades previstas son:

- Registro e inicio de sesión.
- Consulta y navegación por el catálogo de productos.
- Consulta de categorías y fichas de producto.
- Visualización de las imágenes de cada producto.
- Gestión de direcciones de envío.
- Gestión de productos favoritos.
- Gestión del carrito de compra.
- Creación y consulta de pedidos.
- Consulta del estado de los pedidos.
- Aplicación de cupones de descuento cuando se cumplan sus condiciones.
- Consulta de eventos e inscripción en ellos.
- Consulta de resultados de eventos cuando estén disponibles.

### 3.2. Aplicación de administración

La aplicación de administración está destinada al personal responsable de gestionar la tienda. El modelo de datos contempla usuarios con rol `ADMIN`, diferenciados de los clientes mediante el campo `users.role`.

Las operaciones de administración previstas incluyen:

- Gestión de productos y categorías.
- Gestión de imágenes de producto.
- Consulta y gestión de pedidos.
- Consulta y actualización del inventario.
- Registro de movimientos de stock.
- Gestión de cupones y promociones.
- Gestión de eventos, inscripciones y resultados.
- Consulta de información de usuarios.

La disponibilidad exacta de cada operación dependerá de su implementación en el backend y en la aplicación de escritorio.

## 4. Actores del sistema

| Actor | Descripción | Responsabilidades principales |
|---|---|---|
| Cliente (`CUSTOMER`) | Usuario que utiliza la aplicación de tienda. | Consultar productos, gestionar sus datos, comprar y participar en eventos. |
| Administrador (`ADMIN`) | Usuario con permisos de administración. | Gestionar el catálogo, pedidos, inventario, promociones y eventos. |
| API REST | Capa de comunicación entre las aplicaciones y la base de datos. | Recibir solicitudes, validar datos, aplicar reglas de negocio y devolver respuestas. |
| Base de datos | Almacén central de información de HOLOKAI. | Persistir los datos y mantener la integridad referencial. |

## 5. Requisitos funcionales

Los requisitos siguientes describen el comportamiento funcional previsto a partir del alcance del proyecto y de las entidades disponibles en la base de datos. No constituyen una afirmación de que todos estén implementados actualmente.

### RF-01. Gestión de usuarios

El sistema permitirá registrar usuarios y almacenar sus datos personales, credenciales, teléfono, imagen de perfil, rol y estado de la cuenta.

### RF-02. Autenticación

El sistema permitirá identificar a los usuarios mediante sus credenciales. Las contraseñas se almacenarán como hash en `users.password_hash`, nunca como texto plano. El algoritmo y el mecanismo concreto de autenticación deben definirse en el backend.

### RF-03. Gestión de direcciones

Los clientes podrán disponer de varias direcciones de envío y seleccionar una como predeterminada. La base de datos limita a una la dirección predeterminada por usuario.

### RF-04. Consulta del catálogo

El sistema permitirá consultar los productos disponibles y su información, incluyendo nombre, descripción, SKU, precio, stock, estado y categoría.

### RF-05. Gestión de categorías

El catálogo se organizará mediante categorías. Una categoría podrá depender de otra categoría superior mediante `categories.parent_id`.

### RF-06. Imágenes de producto

Cada producto podrá tener varias imágenes ordenadas por posición. La base de datos permite como máximo una imagen principal por producto.

### RF-07. Favoritos

Los clientes podrán marcar productos como favoritos. No se permitirá registrar dos veces el mismo producto como favorito del mismo usuario.

### RF-08. Carrito de compra

El sistema contemplará carritos asociados a usuarios y líneas de carrito con producto y cantidad. Un usuario podrá tener varios carritos históricos, pero solo uno activo.

### RF-09. Pedidos

El sistema permitirá generar pedidos asociados a un cliente. El pedido conservará una copia de los datos de envío y los importes calculados en el momento de la compra.

### RF-10. Líneas de pedido

Cada pedido podrá incluir líneas con el producto, nombre, SKU, precio unitario, cantidad y subtotal correspondientes al momento de la compra.

### RF-11. Pagos

El sistema almacenará los pagos asociados a los pedidos, incluyendo método, importe, estado y referencia de transacción cuando exista. La integración con una pasarela externa no queda definida por el esquema de base de datos.

### RF-12. Cupones

El sistema contemplará cupones porcentuales o de importe fijo, con condiciones de compra mínima, límites de uso y periodo de validez.

### RF-13. Canje de cupones

Se registrará el uso de cupones por parte de los usuarios y su asociación con pedidos. La base de datos impide que un mismo usuario canjee dos veces el mismo cupón.

### RF-14. Inventario

El sistema almacenará las unidades disponibles de cada producto y un histórico de movimientos de stock. La actualización coordinada del stock y el registro del movimiento deberá realizarse desde la lógica del backend.

### RF-15. Eventos

El sistema permitirá almacenar eventos relacionados con la comunidad TCG, como torneos o actividades, con información sobre fechas, ubicación, aforo, precio de inscripción y premios.

### RF-16. Inscripciones

Los usuarios podrán tener inscripciones asociadas a eventos. No se permitirá duplicar la inscripción de un mismo usuario en un mismo evento.

### RF-17. Resultados

El sistema podrá guardar la posición, los puntos, el premio y las observaciones correspondientes a los participantes de un evento. Solo podrá existir un resultado por participante y evento.

## 6. Requisitos no funcionales

### RNF-01. Persistencia

La información se almacenará en una base de datos relacional MySQL utilizando el motor InnoDB.

### RNF-02. Integridad

Las claves primarias, claves foráneas, restricciones `UNIQUE` y restricciones `CHECK` deberán utilizarse para evitar registros inconsistentes.

### RNF-03. Seguridad

Las contraseñas deberán almacenarse mediante funciones de hash adecuadas. Las operaciones privadas deberán comprobar la identidad del usuario y sus permisos.

### RNF-04. Comunicación

La comunicación entre las aplicaciones y el backend se realizará mediante una API REST y el intercambio de datos en formato JSON, según el diseño previsto.

### RNF-05. Mantenibilidad

La separación entre aplicaciones cliente, administración, API y base de datos facilitará el mantenimiento y la ampliación del sistema.

### RNF-06. Usabilidad

Las interfaces deberán presentar la información de forma clara y permitir realizar las operaciones habituales sin pasos innecesarios.

### RNF-07. Consistencia de datos

Las operaciones que afecten a varias tablas relacionadas, como crear un pedido o registrar un pago, deberán ejecutarse de forma controlada y utilizar transacciones cuando sea necesario.

## 7. Reglas de negocio

- El correo electrónico de cada usuario será único.
- Los roles contemplados son `CUSTOMER` y `ADMIN`.
- Un usuario podrá tener varias direcciones, pero solo una podrá estar marcada como predeterminada.
- Cada producto pertenecerá a una categoría.
- El SKU de un producto será único.
- Un producto podrá tener varias imágenes, pero como máximo una será principal.
- Un usuario podrá tener varios carritos históricos, pero solo uno podrá estar en estado `ACTIVE`.
- Un producto solo podrá aparecer una vez dentro de un mismo carrito; para cambiar las unidades se actualizará su cantidad.
- Un usuario no podrá guardar dos veces el mismo producto en favoritos.
- El número de pedido será único.
- El pedido conservará los datos de envío y los importes de la compra para mantener el histórico.
- Las cantidades de las líneas de carrito y pedido deberán ser superiores a cero.
- El subtotal de una línea de pedido deberá corresponder al precio unitario multiplicado por la cantidad.
- El total del pedido deberá cumplir la fórmula `subtotal - discount + shipping_cost`.
- Los cupones podrán tener un máximo de usos y un periodo de validez.
- Un usuario solo podrá canjear una vez un mismo cupón.
- El stock no podrá ser negativo por tratarse de un entero `UNSIGNED`; las operaciones de compra deberán comprobar que hay unidades suficientes.
- Un usuario solo podrá inscribirse una vez en cada evento.
- Un resultado deberá corresponder a una inscripción existente.
- No podrá repetirse la posición de un participante dentro del mismo evento.

## 8. Arquitectura general

La arquitectura lógica prevista se divide en cuatro partes:

1. **Aplicación de cliente:** interfaz utilizada por los compradores para acceder al catálogo y a las funciones de compra y eventos.
2. **Aplicación de administración:** interfaz de escritorio destinada a las tareas de gestión de HOLOKAI.
3. **API REST:** capa intermedia que recibe las peticiones, valida la información, aplica las reglas de negocio y accede a la base de datos.
4. **Base de datos MySQL:** almacenamiento central de los datos del sistema.

```mermaid
flowchart TD
    A[Aplicación de cliente] --> C[API REST]
    B[Aplicación de administración] --> C
    C --> D[(Base de datos MySQL)]
```

## 9. Modelo de datos relacionado

La base de datos `holokai` contiene 17 tablas agrupadas en los siguientes módulos:

- Usuarios y direcciones: `users`, `addresses`.
- Catálogo: `categories`, `products`, `product_images`.
- Compra: `carts`, `cart_items`, `favorites`, `orders`, `order_items`, `payments`.
- Promociones: `coupons`, `coupon_redemptions`.
- Inventario: `stock_movements`.
- Eventos: `events`, `event_registrations`, `event_results`.

La descripción detallada de las columnas se encuentra en `data-dictionary.md`. Las relaciones y cardinalidades se representan en `data-model.md`, mientras que `database.md` documenta la estructura física y sus restricciones.

## 10. Estado de implementación y aspectos pendientes de validación

- FastAPI persiste las operaciones mediante SQLAlchemy en el esquema MySQL existente y usa transacciones por petición. La aplicación no crea ni migra automáticamente la base de datos: hay que cargar el script SQL fuente.
- El OpenAPI exportado se genera desde las rutas ejecutables. Incluye catálogo, usuarios, compra, pagos, promociones, inventario y eventos.
- Android Java cubre registro/inicio de sesión, catálogo/categorías, favoritos, carrito, checkout con datos de envío/cupón, gestión de direcciones, eventos e historial de pedidos.
- WinForms permite autenticación de administrador, consulta de módulos principales y formularios tipados para catálogo, imágenes, pedidos, inventario, eventos, inscripciones/resultados, cupones y cuentas.
- La suite automatizada valida persistencia y flujos representativos en SQLite. MySQL97 local requiere credenciales que aún no están configuradas en `API/.env`; el servidor rechazó el acceso anónimo de `root`. Android se compila con Gradle y se instaló/arrancó en el AVD, pero no se verificó un flujo de datos móvil contra el backend con MySQL.
- No se ha integrado una pasarela de pago externa; `SIMULATED` es el método definido por el esquema.

## 11. Documentación relacionada

- `database.md`: estructura y reglas de la base de datos.
- `data-dictionary.md`: descripción de tablas y columnas.
- `data-model.md`: diagrama entidad-relación y cardinalidades.
- `api.md`: propuesta de interfaz de comunicación REST.
