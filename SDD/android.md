# Aplicación Android - HOLOKAI

## 1. Introducción

La aplicación Android de HOLOKAI constituye la interfaz móvil destinada a los usuarios de la plataforma.

Su objetivo es proporcionar un entorno accesible e intuitivo desde el que los usuarios puedan registrarse, iniciar sesión, consultar el catálogo de productos y utilizar las funcionalidades disponibles en el sistema.

La aplicación se desarrollará utilizando Java como lenguaje de programación y Android Studio como entorno de desarrollo.

La comunicación con el servidor se realizará mediante peticiones HTTP a la API REST desarrollada con Python y FastAPI. De esta manera, la aplicación podrá consultar y modificar información sin necesidad de acceder directamente a la base de datos.

## 2. Objetivos de la aplicación

Los principales objetivos de la aplicación Android son:

- Proporcionar acceso a las funcionalidades de HOLOKAI desde dispositivos móviles.
- Permitir el registro y la autenticación de usuarios.
- Facilitar la consulta y navegación por el catálogo de productos.
- Permitir la consulta de las categorías disponibles.
- Proporcionar herramientas para gestionar el perfil personal.
- Permitir la gestión del carrito de compra.
- Mantener la información sincronizada con el servidor.
- Ofrecer una interfaz intuitiva y adaptada a dispositivos Android.

## 3. Tecnologías utilizadas

Para el desarrollo de la aplicación se utilizarán las siguientes tecnologías:

| Tecnología | Utilización |
|---|---|
| Android Studio | Entorno de desarrollo integrado (IDE). |
| Java | Lenguaje principal de programación. |
| Android SDK | Herramientas y bibliotecas para desarrollar aplicaciones Android. |
| XML | Definición de las interfaces gráficas mediante layouts. |
| HTTP | Comunicación con el backend. |
| JSON | Intercambio de información con la API REST. |
| FastAPI | Backend que proporciona los servicios de la aplicación. |

La aplicación seguirá una estructura organizada, separando las interfaces gráficas, la lógica de presentación y las operaciones de comunicación con el servidor.

## 4. Tipos de usuario

La aplicación móvil estará orientada principalmente a los usuarios de HOLOKAI.

### 4.1. Usuario no autenticado

Un usuario que todavía no ha iniciado sesión podrá acceder a las funcionalidades públicas de la aplicación.

Entre ellas se contemplan:

- Visualización de la pantalla inicial.
- Consulta del catálogo de productos.
- Navegación por las categorías.
- Acceso a los formularios de registro e inicio de sesión.

Las operaciones que requieran una cuenta deberán solicitar autenticación.

### 4.2. Usuario autenticado

Los usuarios que hayan iniciado sesión podrán acceder a las funcionalidades personales de la plataforma.

Entre ellas se contemplan:

- Consulta y modificación del perfil.
- Gestión de los datos personales.
- Consulta del catálogo.
- Gestión del carrito.
- Acceso a las funcionalidades restringidas a usuarios registrados.

## 5. Estructura de la aplicación

La aplicación se organizará mediante diferentes pantallas o secciones que permitirán al usuario acceder a las funcionalidades principales.

### 5.1. Pantalla de inicio

Será la pantalla principal de la aplicación.

Su finalidad será proporcionar acceso rápido a las distintas secciones de HOLOKAI.

Podrá incluir:

- Acceso al catálogo.
- Acceso a las categorías.
- Acceso al perfil de usuario.
- Acceso al carrito.
- Opciones de inicio de sesión o cierre de sesión, según el estado de autenticación.

### 5.2. Pantalla de registro

Permitirá a los nuevos usuarios crear una cuenta en HOLOKAI.

El formulario recogerá los datos personales necesarios para el registro y enviará la información al endpoint correspondiente de la API.

La aplicación mostrará el resultado de la operación e informará al usuario en caso de errores de validación o registro.

### 5.3. Pantalla de inicio de sesión

Permitirá a los usuarios registrados acceder a su cuenta.

El usuario introducirá sus credenciales y la aplicación enviará una petición de autenticación al backend.

Si la autenticación se realiza correctamente, la aplicación gestionará la sesión del usuario y permitirá acceder a las funcionalidades restringidas.

### 5.4. Pantalla de catálogo

Permitirá consultar los productos disponibles en HOLOKAI.

La información se obtendrá mediante la API REST e incluirá los datos de los productos disponibles para su visualización.

La pantalla podrá mostrar:

- Nombre del producto.
- Descripción.
- Precio.
- Imagen asociada.
- Categoría.
- Información adicional disponible.

### 5.5. Pantalla de categorías

Permitirá consultar las distintas categorías existentes y navegar por ellas.

Las categorías se obtendrán desde el backend, evitando almacenar una copia independiente de la información.

Al seleccionar una categoría, la aplicación podrá mostrar los productos relacionados con ella, de acuerdo con las funcionalidades proporcionadas por la API.

### 5.6. Pantalla de detalle del producto

Permitirá consultar información más detallada sobre un producto seleccionado.

Podrá mostrar:

- Nombre.
- Descripción.
- Precio.
- Imágenes.
- Categoría.
- Disponibilidad (Este dato depende de la cantidad de Stock en la BBDD).

Desde esta pantalla se podrá acceder a las acciones disponibles para el producto, como añadirlo al carrito, si corresponde.

### 5.7. Pantalla del carrito

Permitirá consultar los productos que el usuario haya añadido a su carrito.

Las funcionalidades previstas son:

- Consultar los elementos del carrito.
- Añadir productos.
- Modificar las cantidades.
- Eliminar productos.
- Consultar el importe correspondiente.

Las operaciones se realizarán mediante los endpoints de gestión de carritos y elementos del carrito.

### 5.8. Pantalla de perfil

Permitirá al usuario consultar y modificar sus datos personales.

Entre las funcionalidades previstas se encuentran:

- Consultar la información del perfil.
- Modificar los datos básicos.
- Actualizar el avatar, si está contemplado en la implementación.
- Gestionar los datos de acceso.
- Cerrar sesión.

Las modificaciones se enviarán al backend para mantener actualizada la información de la cuenta.

## 6. Navegación

La navegación se diseñará para que el usuario pueda acceder fácilmente a las secciones principales.

Se podrá utilizar una barra de navegación inferior para facilitar el acceso a las secciones más importantes, como:

- Inicio.
- Catálogo.
- Carrito.
- Perfil.

Las pantallas de registro e inicio de sesión estarán disponibles desde las opciones correspondientes de la aplicación.

La navegación deberá adaptarse al estado de autenticación del usuario, ocultando o restringiendo las funcionalidades que requieran iniciar sesión.

## 7. Comunicación con el backend

La aplicación Android se comunicará con el backend mediante la API REST de HOLOKAI.

Las peticiones se realizarán mediante HTTP y utilizarán JSON para enviar y recibir información.

La comunicación seguirá el siguiente procedimiento:

1. El usuario realiza una acción desde la interfaz.
2. La aplicación prepara la petición correspondiente.
3. Se envía una solicitud HTTP al endpoint de FastAPI.
4. El backend valida los datos recibidos.
5. Se ejecuta la operación correspondiente sobre la base de datos.
6. El servidor devuelve una respuesta HTTP.
7. La aplicación procesa la respuesta y actualiza la interfaz.

La aplicación no tendrá acceso directo a la base de datos.

### 7.1. Módulos de comunicación

La aplicación consumirá los servicios correspondientes a los siguientes módulos:

| Módulo | Funcionalidad |
|---|---|
| Usuarios | Registro, consulta y modificación de perfiles. |
| Autenticación | Inicio de sesión y gestión de acceso. |
| Productos | Consulta del catálogo y detalles de productos. |
| Categorías | Consulta de categorías. |
| Imágenes | Obtención de imágenes asociadas a productos. |
| Carritos | Creación y consulta de carritos. |
| Elementos del carrito | Incorporación, modificación y eliminación de productos. |

La disponibilidad concreta de cada operación dependerá de los endpoints implementados en el backend.

## 8. Gestión de errores

La aplicación deberá gestionar adecuadamente los errores que puedan producirse durante su funcionamiento.

Se contemplarán principalmente los siguientes casos:

- Errores de conexión con el servidor.
- Ausencia de conexión a Internet.
- Credenciales incorrectas.
- Datos introducidos con un formato no válido.
- Recursos no encontrados.
- Operaciones no autorizadas.
- Errores internos del servidor.
- Respuestas inesperadas de la API.

Los errores se mostrarán mediante mensajes comprensibles para el usuario, evitando exponer información técnica o sensible