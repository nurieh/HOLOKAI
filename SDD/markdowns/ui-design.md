# Diseño de interfaces de usuario (UI Design)

## 1. Introducción

Este documento describe la propuesta de diseño de las interfaces de usuario del sistema HOLOKAI. Su objetivo es establecer una estructura visual coherente para las aplicaciones que forman parte del proyecto, facilitando la navegación y el acceso a las distintas funcionalidades.

El sistema contará con dos aplicaciones cliente:

- **Aplicación Android:** orientada a los usuarios finales, permitirá consultar el catálogo, visualizar productos, gestionar el carrito y acceder al perfil personal.
- **Aplicación de escritorio:** orientada principalmente a la administración del sistema, permitirá gestionar la información disponible mediante una interfaz adaptada a ordenadores.

Ambas aplicaciones se comunicarán con el backend mediante la API REST desarrollada con FastAPI.

## 2. Principios generales de diseño

El diseño de las interfaces seguirá una serie de principios comunes para garantizar una experiencia de usuario clara y consistente.

### 2.1. Simplicidad

Las pantallas deberán mostrar únicamente la información y las opciones necesarias para cada funcionalidad, evitando elementos visuales innecesarios.

### 2.2. Facilidad de navegación

La estructura de navegación deberá permitir acceder rápidamente a las principales secciones de cada aplicación.

### 2.3. Consistencia visual

Se mantendrá una línea visual coherente en cuanto a colores, tipografía, botones, iconos y distribución de los elementos.

### 2.4. Claridad de la información

Los textos, etiquetas y mensajes deberán ser comprensibles. Las acciones principales deberán distinguirse visualmente de las secundarias.

### 2.5. Gestión de errores

Cuando se produzca un error durante una operación, la aplicación deberá mostrar un mensaje informativo que permita al usuario comprender qué ha sucedido.

### 2.6. Adaptación al dispositivo

Cada aplicación tendrá una distribución adaptada a su entorno: navegación táctil y pantallas de tamaño reducido en Android, y navegación mediante ratón y teclado en Windows Forms.

## 3. Identidad visual

Se propone establecer una identidad visual común para ambas aplicaciones, adaptando su presentación a las características de cada plataforma.

Los siguientes elementos servirán como referencia durante el desarrollo:

| Elemento | Propuesta |
|---|---|
| Color principal | Un color corporativo que identifique a HOLOKAI. |
| Color secundario | Un tono complementario para acciones y elementos destacados. |
| Fondo | Tonos neutros que faciliten la lectura. |
| Tipografía | Tipografía sencilla y legible. |
| Botones | Diseño uniforme, con textos claros y estados visuales diferenciados. |
| Iconografía | Iconos sencillos y reconocibles para las principales funcionalidades. |
| Imágenes | Imágenes de productos con una presentación uniforme. |

Los colores y recursos gráficos definitivos deberán ajustarse a la identidad visual establecida para el proyecto.

## 4. Diseño de la aplicación Android

La aplicación Android se desarrollará utilizando Android Studio y Java. Su interfaz estará orientada a facilitar la consulta del catálogo y la gestión de las funcionalidades disponibles para los usuarios.

### 4.1. Pantalla de inicio

Será la pantalla principal de la aplicación. Permitirá acceder al catálogo y a las principales secciones.

Elementos previstos:

- Identidad visual de HOLOKAI.
- Acceso al catálogo.
- Acceso al perfil del usuario.
- Acceso al carrito.
- Navegación hacia las distintas secciones.

### 4.2. Pantalla de registro

Permitirá crear una cuenta introduciendo los datos personales necesarios.

Elementos previstos:

- Campos de introducción de datos.
- Validación de campos obligatorios.
- Botón para completar el registro.
- Acceso a la pantalla de inicio de sesión.
- Mensajes de validación y errores.

### 4.3. Pantalla de inicio de sesión

Permitirá acceder a una cuenta existente.

Elementos previstos:

- Campo de correo electrónico.
- Campo de contraseña.
- Botón de inicio de sesión.
- Acceso al registro.
- Mensajes informativos en caso de error.

### 4.4. Pantalla del catálogo

Mostrará los productos disponibles en el sistema.

Elementos previstos:

- Listado de productos.
- Imágenes de los productos cuando estén disponibles.
- Nombre y precio.
- Acceso al detalle de cada producto.
- Posibilidad de navegar por categorías.

Se propone utilizar una distribución en tarjetas para facilitar la visualización de los productos.

### 4.5. Pantalla de detalle del producto

Permitirá consultar la información completa de un producto seleccionado.

Elementos previstos:

- Imagen o imágenes del producto.
- Nombre.
- Descripción.
- Precio.
- Información adicional disponible.
- Acción para añadir el producto al carrito, cuando corresponda.

### 4.6. Pantalla del carrito

Permitirá consultar y gestionar los productos seleccionados por el usuario.

Elementos previstos:

- Listado de elementos del carrito.
- Información de cada producto.
- Cantidad de unidades.
- Opciones para modificar o eliminar elementos.
- Resumen de la información del carrito.

No se contempla en esta propuesta un proceso de pago o finalización de compra, ya que no forma parte de las funcionalidades confirmadas.

### 4.7. Pantalla de perfil

Permitirá consultar y modificar los datos personales del usuario.

Elementos previstos:

- Información básica del usuario.
- Avatar, si está disponible.
- Opciones para modificar los datos personales.
- Opción para cambiar la contraseña.
- Opción para actualizar la imagen de perfil, si está implementada.

## 5. Diseño de la aplicación de escritorio

La aplicación de escritorio se desarrollará utilizando C# y Windows Forms. Estará orientada principalmente a las tareas de administración y gestión de los datos del sistema.

La interfaz priorizará la claridad, la organización de la información y la facilidad para realizar operaciones sobre los registros.

### 5.1. Pantalla de inicio de sesión

Será el punto de entrada a la aplicación administrativa.

Elementos previstos:

- Identidad visual de HOLOKAI.
- Campo de usuario o correo electrónico.
- Campo de contraseña.
- Botón de acceso.
- Mensajes de error o validación.

### 5.2. Panel principal

Después de iniciar sesión correctamente y comprobar los permisos correspondientes, se mostrará el panel principal.

Elementos previstos:

- Menú de navegación.
- Acceso a la gestión de usuarios.
- Acceso a la gestión de productos.
- Acceso a la gestión de categorías.
- Acceso a la gestión de imágenes de productos, si corresponde.
- Opción para cerrar sesión.

### 5.3. Gestión de usuarios

Permitirá consultar y gestionar los usuarios registrados en el sistema, de acuerdo con las operaciones disponibles en la API.

Elementos previstos:

- Tabla con el listado de usuarios.
- Información básica de cada usuario.
- Opciones para consultar y modificar datos.
- Opción para desactivar usuarios, si está permitida.
- Mensajes de confirmación y errores.

Las contraseñas y sus hashes nunca deberán mostrarse en la interfaz.

### 5.4. Gestión de productos

Permitirá administrar la información del catálogo.

Elementos previstos:

- Tabla con los productos existentes.
- Información básica de cada producto.
- Formulario para crear productos.
- Formulario para modificar productos.
- Opciones para gestionar su estado.
- Acceso a la información de sus imágenes.

### 5.5. Gestión de categorías

Permitirá consultar y gestionar las categorías del catálogo.

Elementos previstos:

- Listado de categorías.
- Información de cada categoría.
- Formulario para crear categorías.
- Formulario para modificar categorías.
- Mensajes de confirmación y errores.

### 5.6. Gestión de imágenes

Cuando las operaciones correspondientes estén disponibles, se podrá gestionar la información asociada a las imágenes de los productos.

Elementos previstos:

- Visualización de las imágenes disponibles.
- Identificación del producto asociado.
- Opciones para añadir o actualizar imágenes, según las capacidades de la API.

## 6. Organización y navegación

Cada aplicación tendrá un sistema de navegación adaptado a su plataforma.

### 6.1. Navegación en Android

Se propone utilizar una navegación sencilla que permita acceder a las secciones principales sin tener que recorrer múltiples pantallas.

La estructura prevista será:

```text
Aplicación HOLOKAI
│
├── Inicio
│
├── Catálogo
│   ├── Categorías
│   ├── Listado de productos
│   └── Detalle del producto
│
├── Carrito
│
├── Perfil
│   ├── Consultar datos
│   └── Modificar datos
│
├── Inicio de sesión
│
└── Registro
```

Las secciones que requieran autenticación deberán controlar previamente el estado de la sesión.

### 6.2. Navegación en escritorio

Se propone una estructura basada en un formulario principal con un menú lateral o superior desde el que se accederá a las distintas secciones administrativas.

```text
Aplicación HOLOKAI Desktop
│
├── Inicio de sesión
│
└── Panel principal
    │
    ├── Gestión de usuarios
    │
    ├── Gestión de productos
    │
    ├── Gestión de categorías
    │
    ├── Gestión de imágenes
    │
    └── Cerrar sesión
```

## 7. Componentes de interfaz

Para mantener la coherencia visual, se utilizarán componentes reutilizables siempre que sea posible.

| Componente | Aplicación Android | Aplicación de escritorio |
|---|---|---|
| Botones | Botones de acciones y navegación. | Botones de formularios y operaciones. |
| Campos de texto | Introducción de datos y búsquedas. | Introducción y edición de información. |
| Listados | Listas o tarjetas de productos. | Tablas de registros. |
| Imágenes | Imágenes de productos y avatar. | Previsualización de imágenes. |
| Mensajes | Avisos y errores en pantalla. | Cuadros de diálogo y etiquetas informativas. |
| Navegación | Menús y elementos de navegación. | Menú lateral o superior. |

## 8. Comunicación entre interfaz y API

Las interfaces no accederán directamente a la base de datos. Todas las operaciones que requieran consultar o modificar información se realizarán mediante la API REST.

El funcionamiento general será el siguiente:

1. El usuario realiza una acción desde la interfaz.
2. La aplicación prepara la solicitud correspondiente.
3. La solicitud se envía al endpoint de la API.
4. FastAPI procesa la operación y accede a la base de datos cuando es necesario.
5. La API devuelve una respuesta.
6. La aplicación interpreta el resultado y actualiza la interfaz.

La comunicación utilizará HTTP y el intercambio de información se realizará mediante JSON, de acuerdo con los contratos definidos por la API.

## 9. Tratamiento de errores y validaciones

Las aplicaciones deberán contemplar diferentes situaciones que puedan producirse durante su utilización.

Entre ellas:

- Campos obligatorios sin completar.
- Datos introducidos con un formato incorrecto.
- Credenciales incorrectas.
- Registros inexistentes.
- Problemas de conexión con la API.
- Errores devueltos por el backend.
- Operaciones que no puedan completarse por falta de permisos.

Los mensajes deberán ser claros y proporcionar información suficiente para que el usuario pueda corregir el problema o comprender la situación.

## 10. Accesibilidad y usabilidad

Se tendrán en cuenta los siguientes criterios:

- Utilizar textos legibles y tamaños adecuados.
- Mantener un contraste suficiente entre texto y fondo.
- Evitar interfaces sobrecargadas.
- Utilizar etiquetas descriptivas en los campos de entrada.
- Diferenciar visualmente las acciones principales.
- Proporcionar confirmaciones para operaciones importantes.
- Mantener una navegación coherente entre pantallas.

## 11. Consideraciones finales

El diseño descrito establece una base común para la implementación de las interfaces de HOLOKAI.

La aplicación Android estará centrada en la experiencia del usuario final y en la consulta del catálogo, mientras que la aplicación de escritorio priorizará las tareas administrativas y la gestión de la información.

Las propuestas visuales podrán evolucionar durante el desarrollo, siempre manteniendo los principios de simplicidad, consistencia y facilidad de uso, así como la separación entre las aplicaciones cliente, la API REST y la base de datos.