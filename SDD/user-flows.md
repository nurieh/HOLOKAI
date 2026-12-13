# Flujos de usuario (User Flows)

## 1. Introducción

Este documento describe los principales flujos de interacción previstos para el sistema HOLOKAI. Su objetivo es representar los pasos que seguirán los distintos tipos de usuarios al utilizar las aplicaciones del sistema y cómo estas se comunicarán con el backend mediante la API REST.

Los flujos se han definido teniendo en cuenta los módulos disponibles en la API y las funcionalidades previstas para las aplicaciones cliente:

- **Aplicación Android:** destinada a los usuarios que consultarán el catálogo, gestionarán su perfil y utilizarán el carrito.
- **Aplicación de escritorio:** destinada principalmente a tareas de administración y gestión del sistema.
- **API REST:** encargada de procesar las solicitudes, aplicar las validaciones correspondientes y comunicarse con la base de datos.

Los diagramas representan el comportamiento funcional esperado, por lo que algunos pasos podrán ajustarse durante el desarrollo de las aplicaciones.

## 2. Tipos de usuario

Se contemplan los siguientes perfiles de usuario:

| Tipo de usuario | Descripción |
|---|---|
| Usuario no autenticado | Puede acceder a las funcionalidades públicas, como el registro y la consulta del catálogo. |
| Usuario autenticado | Puede acceder a su perfil y utilizar las funcionalidades asociadas a su cuenta, como la gestión del carrito. |
| Administrador | Puede acceder a la aplicación de escritorio y realizar las operaciones administrativas que permita el sistema. |

El acceso a las operaciones restringidas dependerá de las validaciones y permisos establecidos en el backend.

## 3. Registro de usuario

Este flujo representa el proceso mediante el cual una persona crea una cuenta en HOLOKAI.

El usuario accede al formulario de registro, introduce sus datos y envía la solicitud. La aplicación transmite la información a la API, que valida los datos y realiza el registro si son correctos.

```mermaid
flowchart TD
    A([Inicio]) --> B[Acceder a la pantalla de registro]
    B --> C[Introducir los datos personales]
    C --> D[Enviar formulario]
    D --> E[La aplicación envía los datos a la API]
    E --> F{¿Los datos son válidos?}
    F -- No --> G[Mostrar errores de validación]
    G --> C
    F -- Sí --> H[La API registra el usuario]
    H --> I{¿Registro correcto?}
    I -- No --> J[Mostrar mensaje de error]
    J --> C
    I -- Sí --> K[Mostrar confirmación de registro]
    K --> L([Fin])
```

**Resultado esperado:** el usuario queda registrado en el sistema y puede continuar con el proceso de inicio de sesión.

## 4. Inicio de sesión

Este flujo describe cómo un usuario accede a su cuenta mediante sus credenciales.

La aplicación envía las credenciales a la API, que comprueba si son correctas y devuelve el resultado de la autenticación.

```mermaid
flowchart TD
    A([Inicio]) --> B[Acceder a la pantalla de inicio de sesión]
    B --> C[Introducir correo y contraseña]
    C --> D[Enviar credenciales]
    D --> E[La aplicación realiza la solicitud a la API]
    E --> F{¿Credenciales correctas?}
    F -- No --> G[Mostrar mensaje de error]
    G --> C
    F -- Sí --> H[Completar el acceso a la cuenta]
    H --> I[Acceder a la pantalla principal]
    I --> J([Fin])
```

**Resultado esperado:** el usuario accede a las funcionalidades correspondientes a su cuenta, siempre que la autenticación se haya completado correctamente.

## 5. Consulta y navegación por el catálogo

Este flujo representa la consulta del catálogo de productos desde la aplicación Android.

El usuario puede consultar las categorías disponibles, seleccionar una categoría y visualizar los productos asociados. La información se obtiene mediante peticiones a la API REST.

```mermaid
flowchart TD
    A([Inicio]) --> B[Acceder al catálogo]
    B --> C[Solicitar categorías a la API]
    C --> D[Mostrar categorías disponibles]
    D --> E[Seleccionar una categoría]
    E --> F[Solicitar productos a la API]
    F --> G{¿Hay productos disponibles?}
    G -- No --> H[Mostrar catálogo vacío]
    G -- Sí --> I[Mostrar listado de productos]
    H --> J([Fin])
    I --> K[Seleccionar un producto]
    K --> L[Consultar información del producto]
    L --> M[Mostrar detalle del producto]
    M --> J
```

**Resultado esperado:** el usuario puede navegar por las categorías y consultar los productos disponibles.

## 6. Consulta del detalle de un producto

Este flujo representa la consulta de información detallada de un producto seleccionado en el catálogo.

La aplicación solicita a la API los datos del producto y, cuando corresponda, la información de sus imágenes.

```mermaid
flowchart TD
    A([Inicio]) --> B[Seleccionar un producto]
    B --> C[Solicitar información a la API]
    C --> D{¿El producto existe?}
    D -- No --> E[Mostrar mensaje de producto no disponible]
    E --> H([Fin])
    D -- Sí --> F[Recibir información del producto]
    F --> G[Mostrar descripción, precio e imágenes disponibles]
    G --> I{¿Usuario quiere añadirlo al carrito?}
    I -- Sí --> J[Iniciar flujo de gestión del carrito]
    I -- No --> K[Volver al catálogo]
    J --> H
    K --> H
```

**Resultado esperado:** el usuario puede consultar los datos relevantes del producto y continuar navegando o iniciar su incorporación al carrito.

## 7. Gestión del carrito

Este flujo describe cómo un usuario autenticado puede gestionar los productos de su carrito.

La aplicación se comunica con la API para consultar el carrito y realizar las operaciones correspondientes sobre sus elementos.

```mermaid
flowchart TD
    A([Inicio]) --> B[Acceder al carrito]
    B --> C[Solicitar información del carrito a la API]
    C --> D{¿Existen elementos?}
    D -- No --> E[Mostrar carrito vacío]
    E --> K([Fin])
    D -- Sí --> F[Mostrar elementos del carrito]
    F --> G{¿Qué acción desea realizar?}
    G -- Añadir producto --> H[Seleccionar producto y cantidad]
    H --> I[Enviar solicitud para añadir elemento]
    G -- Modificar elemento --> J[Actualizar cantidad o datos permitidos]
    G -- Eliminar elemento --> L[Solicitar eliminación del elemento]
    I --> M[Actualizar información del carrito]
    J --> M
    L --> M
    M --> N[Mostrar carrito actualizado]
    N --> K
```

**Resultado esperado:** el usuario puede consultar y modificar los elementos de su carrito. Este flujo no contempla todavía la confirmación de pedidos ni el procesamiento de pagos.

## 8. Consulta y modificación del perfil

Este flujo representa las operaciones que un usuario autenticado puede realizar sobre su perfil.

El usuario accede a su información personal y puede consultar o modificar los datos que permita el sistema.

```mermaid
flowchart TD
    A([Inicio]) --> B[Acceder al apartado de perfil]
    B --> C[Solicitar datos del usuario a la API]
    C --> D{¿Se reciben los datos correctamente?}
    D -- No --> E[Mostrar mensaje de error]
    E --> H([Fin])
    D -- Sí --> F[Mostrar información del perfil]
    F --> G{¿Qué acción desea realizar?}
    G -- Consultar --> H
    G -- Editar datos --> I[Modificar los campos permitidos]
    G -- Cambiar contraseña --> J[Introducir los datos necesarios]
    G -- Cambiar avatar --> K[Seleccionar una nueva imagen]
    I --> L[Enviar actualización a la API]
    J --> L
    K --> L
    L --> M{¿Actualización correcta?}
    M -- No --> N[Mostrar mensaje de error]
    N --> F
    M -- Sí --> O[Mostrar confirmación y datos actualizados]
    O --> H
```

**Resultado esperado:** el usuario puede consultar y actualizar la información de su perfil, de acuerdo con las operaciones disponibles en el backend.

## 9. Acceso a la aplicación de escritorio

Este flujo representa el acceso de un administrador a la aplicación de escritorio desarrollada con C# y Windows Forms.

La aplicación solicitará las credenciales y realizará la correspondiente validación mediante la API.

```mermaid
flowchart TD
    A([Inicio]) --> B[Abrir aplicación de escritorio]
    B --> C[Mostrar pantalla de inicio de sesión]
    C --> D[Introducir credenciales]
    D --> E[Enviar solicitud de autenticación a la API]
    E --> F{¿Autenticación correcta?}
    F -- No --> G[Mostrar mensaje de acceso denegado]
    G --> D
    F -- Sí --> H{¿Tiene permisos de administrador?}
    H -- No --> I[Denegar acceso al panel administrativo]
    I --> C
    H -- Sí --> J[Mostrar panel principal]
    J --> K([Fin])
```

**Resultado esperado:** únicamente los usuarios autorizados podrán acceder a las funcionalidades administrativas.

## 10. Gestión administrativa de productos

Este flujo representa el proceso previsto para que un administrador gestione los productos desde la aplicación de escritorio.

Las operaciones se realizarán mediante solicitudes a la API REST, evitando el acceso directo a la base de datos.

```mermaid
flowchart TD
    A([Inicio]) --> B[Acceder al panel administrativo]
    B --> C[Seleccionar gestión de productos]
    C --> D[Solicitar listado de productos a la API]
    D --> E[Mostrar productos disponibles]
    E --> F{¿Qué operación desea realizar?}
    F -- Consultar --> G[Seleccionar producto]
    G --> H[Mostrar información del producto]
    F -- Crear --> I[Introducir datos del nuevo producto]
    F -- Modificar --> J[Seleccionar producto y editar datos]
    F -- Cambiar estado --> K[Seleccionar producto y modificar estado]
    I --> L[Enviar solicitud a la API]
    J --> L
    K --> L
    L --> M{¿Operación correcta?}
    M -- No --> N[Mostrar mensaje de error]
    N --> E
    M -- Sí --> O[Actualizar listado de productos]
    O --> E
    H --> P([Fin])
```

**Resultado esperado:** el administrador podrá consultar y realizar las operaciones de gestión de productos que estén habilitadas en la API y autorizadas para su cuenta.

## 11. Gestión administrativa de categorías

Este flujo representa la gestión de las categorías del catálogo desde la aplicación de escritorio.

```mermaid
flowchart TD
    A([Inicio]) --> B[Acceder al panel administrativo]
    B --> C[Seleccionar gestión de categorías]
    C --> D[Solicitar categorías a la API]
    D --> E[Mostrar listado de categorías]
    E --> F{¿Qué operación desea realizar?}
    F -- Consultar --> G[Seleccionar categoría]
    G --> H[Mostrar información de la categoría]
    F -- Crear --> I[Introducir datos de la categoría]
    F -- Modificar --> J[Editar datos de una categoría]
    I --> K[Enviar solicitud a la API]
    J --> K
    K --> L{¿Operación correcta?}
    L -- No --> M[Mostrar mensaje de error]
    M --> E
    L -- Sí --> N[Actualizar listado de categorías]
    N --> E
    H --> O([Fin])
```

**Resultado esperado:** el administrador podrá consultar y gestionar las categorías disponibles, siempre que las operaciones correspondientes estén habilitadas en el backend.

## 12. Consideraciones generales

Los flujos descritos establecen el comportamiento previsto de HOLOKAI y deberán tenerse en cuenta durante la implementación de las aplicaciones cliente.

Se tendrán en consideración los siguientes aspectos:

- **Comunicación centralizada:** todas las operaciones de las aplicaciones cliente se realizarán mediante la API REST.
- **Validación de datos:** tanto las aplicaciones como el backend deberán controlar los datos introducidos por los usuarios.
- **Gestión de errores:** se mostrarán mensajes claros cuando una solicitud falle o una operación no pueda completarse.
- **Control de acceso:** las operaciones privadas y administrativas requerirán la autenticación y los permisos correspondientes.
- **Actualización de información:** después de realizar modificaciones, las aplicaciones deberán reflejar los datos devueltos por la API.
- **Separación de responsabilidades:** las aplicaciones cliente se encargarán de la interfaz y la interacción con el usuario, mientras que el backend gestionará la lógica de negocio y el acceso a la base de datos.

Estos diagramas podrán ampliarse o modificarse conforme avance el desarrollo y se concreten las funcionalidades definitivas del sistema.