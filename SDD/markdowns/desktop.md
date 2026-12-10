# Aplicación de escritorio - HOLOKAI

## 1. Introducción

La aplicación de escritorio de HOLOKAI constituye el entorno de administración de la plataforma.

Su objetivo es proporcionar a los administradores una interfaz gráfica desde la que puedan consultar, gestionar y modificar la información del sistema de forma centralizada.

La aplicación se desarrollará utilizando C# y Windows Forms (WinForms), dentro del entorno de desarrollo correspondiente de Microsoft.

La comunicación con el servidor se realizará mediante peticiones HTTP a la API REST desarrollada con Python y FastAPI. De esta manera, todas las operaciones sobre la información se gestionarán desde el backend, evitando el acceso directo a la base de datos.

## 2. Objetivos de la aplicación

Los principales objetivos del panel de administración son:

- Proporcionar una interfaz de gestión accesible desde equipos Windows.
- Permitir el acceso restringido a usuarios autorizados.
- Facilitar la administración de los usuarios registrados.
- Gestionar los productos del catálogo.
- Administrar las categorías disponibles.
- Gestionar las imágenes asociadas a los productos.
- Centralizar las operaciones administrativas mediante la API REST.
- Facilitar la supervisión y el mantenimiento de la información de HOLOKAI.

## 3. Tecnologías utilizadas

Para el desarrollo de la aplicación se utilizarán las siguientes tecnologías:

| Tecnología | Utilización |
|---|---|
| C# | Lenguaje principal de programación. |
| Windows Forms | Desarrollo de las interfaces gráficas. |
| .NET | Plataforma de ejecución de la aplicación. |
| Visual Studio | Entorno de desarrollo integrado. |
| HTTP | Comunicación con el backend. |
| JSON | Intercambio de información con la API REST. |
| FastAPI | Backend que proporciona los servicios administrativos. |

La aplicación estará organizada mediante formularios y componentes reutilizables, separando la interfaz gráfica de las operaciones de comunicación con el servidor.

## 4. Tipo de usuario

La aplicación estará destinada principalmente a los administradores de HOLOKAI.

### 4.1. Administrador

El administrador será el usuario autorizado para acceder al panel de escritorio.

Entre sus responsabilidades se contemplan:

- Consultar los usuarios registrados.
- Gestionar la información de los usuarios.
- Administrar los productos.
- Gestionar las categorías.
- Administrar las imágenes del catálogo.
- Supervisar la información disponible en el sistema.

El acceso a estas operaciones estará condicionado por los permisos establecidos en el backend.

## 5. Estructura de la aplicación

La aplicación se organizará mediante diferentes formularios que permitirán acceder a las distintas secciones administrativas.

### 5.1. Pantalla de inicio de sesión

Será el punto de entrada al panel de administración.

Permitirá introducir las credenciales correspondientes para comprobar la identidad del administrador.

La aplicación enviará los datos a la API de autenticación y, si la operación se realiza correctamente, permitirá acceder al panel principal.

En caso de error, se mostrará un mensaje informativo sin revelar información sensible.

### 5.2. Panel principal

Será la pantalla central desde la que se accederá a las distintas funcionalidades administrativas.

Podrá incluir:

- Menú de navegación.
- Acceso a la gestión de usuarios.
- Acceso a la gestión de productos.
- Acceso a la gestión de categorías.
- Acceso a la gestión de imágenes.
- Información general del sistema.
- Opción para cerrar sesión.

El objetivo será facilitar el acceso rápido a las operaciones administrativas más habituales.

### 5.3. Gestión de usuarios

Esta sección permitirá consultar y administrar las cuentas registradas en HOLOKAI.

Las funcionalidades previstas son:

- Consultar el listado de usuarios.
- Buscar usuarios mediante los criterios disponibles.
- Consultar la información de una cuenta.
- Modificar los datos permitidos.
- Activar o desactivar cuentas, si los permisos y endpoints lo permiten.

Las operaciones se realizarán mediante los endpoints de gestión de usuarios del backend.

### 5.4. Gestión de productos

Esta sección permitirá administrar el catálogo de productos.

Las funcionalidades previstas son:

- Consultar los productos existentes.
- Crear nuevos productos.
- Modificar la información de los productos.
- Consultar los detalles de cada producto.
- Gestionar el estado de los productos, cuando corresponda.
- Asociar los productos con sus categorías.

La información se obtendrá y actualizará mediante la API REST.

### 5.5. Gestión de categorías

Permitirá administrar las categorías utilizadas para organizar el catálogo.

Las operaciones previstas son:

- Consultar las categorías existentes.
- Crear nuevas categorías.
- Modificar sus datos.
- Gestionar las categorías disponibles según las operaciones permitidas por el backend.

La aplicación deberá respetar las relaciones existentes entre categorías y productos.

### 5.6. Gestión de imágenes

Esta sección permitirá consultar y administrar las imágenes asociadas a los productos.

Las funcionalidades dependerán de los endpoints disponibles y podrán incluir:

- Consultar las imágenes registradas.
- Asociar imágenes a productos.
- Modificar o actualizar las imágenes.
- Eliminar asociaciones o imágenes cuando esté permitido.

La gestión de imágenes deberá respetar las relaciones definidas en la base de datos.

## 6. Navegación

La navegación se organizará mediante un menú principal que permitirá acceder a las distintas secciones administrativas.

La estructura prevista será:

- Inicio.
- Usuarios.
- Productos.
- Categorías.
- Imágenes.
- Cerrar sesión.

Cada sección podrá abrirse mediante un formulario específico o un panel integrado en la ventana principal.

Se procurará mantener una navegación sencilla y consistente para facilitar el trabajo administrativo.

## 7. Comunicación con el backend

La aplicación de escritorio se comunicará con el backend mediante la API REST de HOLOKAI.

Las peticiones se realizarán mediante HTTP y utilizarán JSON para intercambiar información.

El funcionamiento general será el siguiente:

1. El administrador selecciona una operación desde la interfaz.
2. La aplicación prepara la petición correspondiente.
3. Se envía una solicitud HTTP al endpoint de FastAPI.
4. El backend valida los datos y comprueba los permisos necesarios.
5. Se ejecuta la operación correspondiente sobre la base de datos.
6. El servidor devuelve una respuesta HTTP.
7. La aplicación procesa la respuesta y actualiza la interfaz.

La aplicación no tendrá acceso directo a la base de datos.

### 7.1. Módulos de comunicación

El panel administrativo utilizará los servicios correspondientes a los siguientes módulos:

| Módulo | Funcionalidad |
|---|---|
| Autenticación | Acceso al panel administrativo. |
| Usuarios | Consulta y administración de cuentas. |
| Productos | Consulta, creación y modificación de productos. |
| Categorías | Consulta y administración de categorías. |
| Imágenes | Consulta y gestión de imágenes de productos. |

La disponibilidad concreta de las operaciones dependerá de los endpoints implementados y de los permisos asignados a los administradores.

## 8. Gestión de errores

La aplicación deberá gestionar adecuadamente los errores que puedan producirse durante las operaciones administrativas.

Se contemplarán principalmente:

- Errores de conexión con el servidor.
- Ausencia de conexión a Internet.
- Credenciales incorrectas.
- Datos introducidos con formatos no válidos.
- Recursos no encontrados.
- Operaciones no autorizadas.
- Errores internos del servidor.
- Respuestas inesperadas de la API.

Los mensajes deberán ser comprensibles para el administrador y permitir identificar el problema sin mostrar información técnica sensible.

También se deberá evitar que los errores de comunicación provoquen bloqueos innecesarios de la interfaz.

## 9. Seguridad

La seguridad del panel de administración será especialmente importante, ya que permitirá realizar operaciones sobre información del sistema.

Se tendrán en cuenta las siguientes medidas:

- Autenticación obligatoria para acceder a las funciones administrativas.
- Comprobación de permisos desde el backend.
- Protección de las credenciales.
- Gestión segura de los datos de sesión.
- Utilización de HTTPS en los entornos de despliegue.
- Validación de los datos antes de enviarlos al servidor.
- Control de las operaciones que modifican o desactivan información.
- Cierre de sesión y eliminación de las credenciales temporales de acceso cuando corresponda.

La aplicación no deberá confiar exclusivamente en las restricciones de la interfaz gráfica. El backend será responsable de verificar que cada operación está autorizada.

## 10. Diseño y experiencia de usuario

El panel de administración deberá presentar una interfaz clara, funcional y coherente con la identidad visual de HOLOKAI.

Se tendrán en cuenta los siguientes criterios:

- Organización de las opciones mediante menús.
- Distribución clara de formularios y tablas.
- Uso de controles propios de Windows Forms.
- Identificación visual de las acciones principales.
- Confirmación de las operaciones importantes.
- Mensajes informativos para las operaciones realizadas.
- Presentación legible de los datos.
- Consistencia visual entre las distintas secciones.

Los colores, tipografías, iconos y demás elementos gráficos se definirán en el documento `ui-design.md`.

## 11. Pruebas de la aplicación

Una vez desarrollada la aplicación, se realizarán diferentes pruebas para comprobar su funcionamiento.

**Pruebas de interfaz:** verificar que los formularios y controles se muestran correctamente.

**Pruebas de navegación:** comprobar el acceso a las distintas secciones del panel.

**Pruebas de comunicación:** verificar el envío de peticiones HTTP y el procesamiento de respuestas JSON.

**Pruebas funcionales:** comprobar las operaciones de gestión de usuarios, productos, categorías e imágenes.

**Pruebas de errores:** verificar el comportamiento ante errores de conexión, validación y autorización.

**Pruebas de seguridad:** comprobar que únicamente los usuarios autorizados pueden acceder a las funciones administrativas.

## 12. Resultado esperado

La aplicación de escritorio de HOLOKAI proporcionará un entorno centralizado para administrar la información y los recursos de la plataforma.

Mediante C# y Windows Forms, ofrecerá una interfaz gráfica que permitirá realizar las operaciones administrativas disponibles a través de la API REST.

Su integración con el backend FastAPI garantizará que las operaciones se realicen de forma centralizada y que la información permanezca sincronizada con el resto de componentes del sistema.