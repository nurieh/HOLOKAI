# 🎴 HOLOKAI

**Plataforma de comercio electrónico especializada en anime, manga y juegos de cartas coleccionables (TCG).**

HOLOKAI es un proyecto de desarrollo de software que consiste en crear una plataforma de comercio electrónico orientada a la venta y gestión de productos relacionados con el anime, el manga y la cultura japonesa.

El proyecto está formado por dos aplicaciones independientes: una aplicación móvil destinada a los clientes y una aplicación de escritorio destinada a la administración de la tienda. Ambas se comunican mediante una API REST desarrollada con FastAPI, que centraliza la lógica de negocio y permite acceder a una base de datos MySQL compartida.

El objetivo es ofrecer una experiencia de compra sencilla e intuitiva a los clientes y facilitar la administración de productos, pedidos, stock, eventos y demás operaciones internas de la tienda.

---

## 📌 Características principales

- **Aplicación móvil:** permite a los clientes registrarse, consultar productos, gestionar favoritos, utilizar el carrito de compra y realizar pedidos.
- **Gestión de clientes:** registro de cuentas, gestión de datos personales y direcciones de envío.
- **Sistema de pedidos:** permite gestionar el proceso de compra, los datos de envío y la aplicación de cupones de descuento.
- **Aplicación de escritorio:** herramienta de administración para gestionar productos, categorías, imágenes, pedidos, inventario, eventos, resultados, cupones y cuentas.
- **Gestión de stock:** control de existencias y registro de movimientos de inventario.
- **Gestión de eventos TCG:** administración de eventos y resultados relacionados con los juegos de cartas coleccionables.
- **API REST:** conecta ambas aplicaciones y centraliza las operaciones del sistema.
- **Base de datos MySQL:** almacenamiento persistente y compartido de la información.
- **Integración entre aplicaciones:** los cambios realizados se reflejan en los datos compartidos a través de la API.
- **Diseño UI/UX:** identidad visual coherente entre las diferentes aplicaciones.

## 🏗️ Arquitectura del proyecto

HOLOKAI sigue una arquitectura basada en la separación de responsabilidades entre las interfaces de usuario, los servicios y el almacenamiento de datos.

```text
                    HOLOKAI
                       |
             +---------+---------+
             |                   |
        APP MÓVIL           APP DESKTOP
        (Android)            (Windows)
             |                   |
             +---------+---------+
                       |
                    API REST
                   (FastAPI)
                       |
                 BASE DE DATOS
                    (MySQL)
```

Ambas aplicaciones utilizan la misma API REST para consultar y modificar la información almacenada en MySQL.

Esta arquitectura permite centralizar la lógica de negocio, mantener los datos sincronizados y facilitar el mantenimiento y la ampliación del sistema.

## 📂 Estructura del repositorio

```text
HOLOKAI/
│
├── .vscode/
│   └── Configuración del entorno de desarrollo
│
├── API/
│   └── Código fuente de la API REST y sus pruebas
│
├── App/
│   ├── APP DESKTOP/
│   │   └── Aplicación de administración para Windows
│   │
│   └── APP MOVIL/
│       └── Aplicación móvil Android
│
├── BBDD/
│   ├── crear_users.sql
│   ├── crear_users2.sql
│   └── holokai_database.sql
│
├── DOCUMENTACION/
│   ├── FIGMA/
│   ├── MEMORIA/
│   │   └── Documentación del proceso de desarrollo
│   └── PRESENTACION/
│       └── Presentación y vídeo demostrativo
│
├── ENTREGA/
│   ├── ANDROID/
│   │   └── APK de la aplicación móvil
│   │
│   ├── DESKTOP/
│   │   └── Publicación de la aplicación Windows
│   │
│   └── DOCUMENTACION/
│       └── Documentación de entrega y auditoría final
│
├── resources/
│   └── Recursos utilizados durante el desarrollo
│
├── SDD/
│   ├── AGENTS.md
│   ├── android.md
│   ├── api.md
│   ├── architecture.md
│   ├── constitution.md
│   ├── data-dictionary.md
│   ├── data-model.md
│   ├── database.md
│   ├── desktop.md
│   ├── plans.md
│   └── spec.md
│
├── LINK FIGMA.txt
│
└── README.md
```

### Descripción de los directorios

| Directorio | Descripción |
|---|---|
| `API/` | Desarrollo de la API REST, configuración y pruebas de integración. |
| `App/` | Contiene las aplicaciones móvil y de escritorio. |
| `BBDD/` | Scripts SQL para la creación y configuración de la base de datos. |
| `DOCUMENTACION/` | Memoria, diseño, presentación y documentación del proyecto. |
| `ENTREGA/` | Versiones finales de las aplicaciones y documentación de entrega. |
| `resources/` | Recursos gráficos y archivos auxiliares. |
| `SDD/` | Especificaciones, arquitectura, modelo de datos y documentación técnica. |

## 💻 Tecnologías

Las tecnologías utilizadas en el desarrollo se organizan según los diferentes componentes del proyecto:

| Componente | Tecnologías |
|---|---|
| Aplicación móvil | Android, Java y XML |
| Aplicación de escritorio | C# y Windows Forms |
| API REST | Python y FastAPI |
| Base de datos | MySQL |
| Comunicación | HTTP y JSON |
| Diseño UI/UX | Figma |
| Pruebas | Postman, pruebas automatizadas y verificación de integración MySQL |

## 📱 Aplicaciones

### Aplicación móvil (Android)

Aplicación destinada a los clientes de HOLOKAI, diseñada para facilitar la consulta de productos y el proceso de compra desde dispositivos móviles.

Entre sus funcionalidades se encuentran:

- Registro y creación de cuentas de usuario.
- Consulta del catálogo de productos y categorías.
- Acceso a la información y detalles de los productos.
- Gestión de productos favoritos.
- Carrito de compra.
- Gestión de direcciones de envío.
- Aplicación de cupones de descuento.
- Realización y gestión del proceso de compra.
- Comunicación con la API para consultar y actualizar la información.

### Aplicación de escritorio (Windows)

Aplicación destinada a la administración interna de HOLOKAI, que permite gestionar los diferentes elementos de la tienda desde una interfaz centralizada.

Incluye las siguientes funcionalidades:

- Gestión de productos.
- Gestión de categorías e imágenes.
- Administración de pedidos.
- Control de inventario y stock.
- Registro y consulta de movimientos de stock.
- Gestión de eventos TCG.
- Gestión de resultados de eventos.
- Administración de cupones de descuento.
- Gestión de cuentas de usuario.

## 🔌 API REST

La API REST actúa como intermediaria entre las aplicaciones y la base de datos.

Se ha desarrollado utilizando **Python y FastAPI**, organizando los diferentes endpoints bajo el prefijo `/api/v1/`.

Entre sus responsabilidades se encuentran:

- Gestionar las operaciones de las aplicaciones.
- Consultar y modificar productos y categorías.
- Gestionar usuarios, direcciones y favoritos.
- Procesar pedidos y operaciones relacionadas con las compras.
- Gestionar cupones, eventos y resultados.
- Controlar las operaciones de inventario y los movimientos de stock.
- Mantener la comunicación con MySQL.
- Garantizar la persistencia de los datos.

La API utiliza SQLAlchemy para la comunicación con MySQL y variables de entorno para gestionar la configuración y las credenciales privadas.

## 🗄️ Base de datos

El proyecto utiliza **MySQL** como sistema gestor de bases de datos.

La base de datos centraliza la información utilizada por ambas aplicaciones, evitando duplicidades y permitiendo trabajar con datos compartidos.

El modelo de datos está formado por 17 tablas relacionadas mediante claves primarias y foráneas.

Entre las principales entidades se encuentran:

- Usuarios y direcciones.
- Productos, categorías e imágenes.
- Favoritos.
- Pedidos y detalles de pedido.
- Cupones.
- Inventario y movimientos de stock.
- Eventos y resultados.

La estructura incluye restricciones, relaciones y mecanismos de integridad para mantener la consistencia de los datos.

## 🧪 Pruebas e integración

Se han realizado pruebas para comprobar el funcionamiento individual de los componentes y la integración entre las aplicaciones.

Las verificaciones finales incluyen:

- Comprobación de la estructura de MySQL: 17 tablas, columnas, índices y claves foráneas.
- Verificación de operaciones SQL directas sobre las principales entidades.
- Comprobación de la persistencia de los datos después de reiniciar un proceso independiente de FastAPI.
- Pruebas automatizadas de la API.
- Comprobación de la compilación de Android.
- Instalación y ejecución de la aplicación móvil en un emulador.
- Compilación de la aplicación de escritorio.
- Comprobación de la comunicación entre las aplicaciones y la API.

También se ha verificado la integración entre el cliente móvil y la aplicación de escritorio mediante los datos compartidos en la base de datos.

## 📚 Documentación

El proyecto cuenta con documentación técnica organizada mediante la metodología **Schema-Driven Development (SDD)**.

Los documentos principales son:

| Documento | Contenido |
|---|---|
| `spec.md` | Especificación de requisitos y funcionalidades. |
| `architecture.md` | Arquitectura general del sistema. |
| `api.md` | Diseño y documentación de la API REST. |
| `database.md` | Diseño y estructura de la base de datos. |
| `data-dictionary.md` | Descripción de los campos y datos. |
| `data-model.md` | Modelo de datos y relaciones. |
| `android.md` | Documentación de la aplicación móvil. |
| `desktop.md` | Documentación de la aplicación de escritorio. |
| `plans.md` | Planificación del desarrollo. |
| `constitution.md` | Principios y reglas del proyecto. |
| `AGENTS.md` | Instrucciones y criterios de desarrollo. |

También se incluye documentación adicional en `DOCUMENTACION/`, los scripts SQL en `BBDD/` y los materiales finales de entrega en `ENTREGA/`.

## 🎨 Diseño del proyecto

El diseño y prototipado de las interfaces se ha realizado mediante **Figma**, definiendo la identidad visual y la organización de las diferentes pantallas.

Se ha buscado mantener una estética coherente con la temática de HOLOKAI, utilizando una interfaz moderna y orientada a la cultura anime y japonesa.

🔗 [Acceder al diseño de HOLOKAI](LINK FIGMA.txt)

## 🚀 Ejecutar el proyecto

Para ejecutar HOLOKAI es necesario preparar los diferentes componentes del sistema.

**1. Base de datos**

- Instalar y configurar MySQL.
- Crear la base de datos utilizando los scripts SQL disponibles en `BBDD/`.
- Configurar el usuario y los permisos correspondientes.

**2. API REST**

- Configurar las variables de entorno necesarias.
- Instalar las dependencias del proyecto.
- Iniciar el servidor FastAPI desde el directorio `API/`.

La API estará disponible, por defecto, en:

`http://127.0.0.1:8000`

Documentación interactiva:

`http://127.0.0.1:8000/docs`

**3. Aplicación móvil**

- Abrir el proyecto Android en Android Studio.
- Configurar la dirección de la API.
- Para utilizar un emulador Android, acceder al servidor local mediante `10.0.2.2:8000`.
- Compilar e instalar la aplicación.

**4. Aplicación de escritorio**

- Abrir la solución de Windows Forms.
- Configurar la dirección de la API como `http://127.0.0.1:8000`.
- Compilar y ejecutar la aplicación.

**Importante:** Los archivos `.env` contienen información privada y no deben incluirse en el repositorio. La configuración de conexión debe realizarse en cada entorno de ejecución.

Los scripts de seed y bootstrap destinados a pruebas están aislados en el entorno `holokai_test`. No deben ejecutarse sobre la base de datos de producción.

## 👥 Proyecto

HOLOKAI es un proyecto académico desarrollado como parte del ciclo formativo de **Desarrollo de Aplicaciones Multiplataforma (DAM)**.

Su desarrollo abarca las diferentes fases del ciclo de vida del software: análisis de requisitos, planificación, diseño de interfaces, modelado de datos, desarrollo de aplicaciones, creación de servicios REST, integración, pruebas y preparación de la entrega final.

El resultado es una plataforma multiplataforma en la que una aplicación móvil y una aplicación de escritorio trabajan sobre una misma API y una base de datos compartida.

---

**HOLOKAI** 🎴  
*One platform. Two experiences. One connected store.*