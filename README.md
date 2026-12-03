# 🎴 HOLOKAI

**Plataforma de comercio electrónico especializada en anime, manga y cultura japonesa.**

HOLOKAI es un proyecto de desarrollo de software que consiste en crear una plataforma de comercio electrónico orientada a la venta de productos relacionados con el anime, el manga y la cultura japonesa.

El proyecto está formado por dos aplicaciones independientes, una aplicación móvil destinada a los clientes y una aplicación de escritorio destinada a la administración de la tienda. Ambas se conectan con una API REST, que permite gestionar la información y comunicarse con la base de datos.

El objetivo es ofrecer una experiencia de compra sencilla e intuitiva para los usuarios y, al mismo tiempo, facilitar la gestión interna de la tienda.

---

## 📌 Características principales

- **Aplicación móvil:** interfaz destinada a los clientes para consultar productos e interactuar con la tienda.
- **Aplicación de escritorio:** herramienta destinada a la administración y gestión interna de HOLOKAI.
- **API REST:** punto de comunicación entre las aplicaciones y el sistema de datos.
- **Base de datos:** almacenamiento y organización de la información del proyecto.
- **Diseño UI/UX:** interfaz diseñada para mantener una identidad visual coherente en las diferentes aplicaciones.

## 🏗️ Arquitectura del proyecto

HOLOKAI sigue una arquitectura basada en la separación de responsabilidades entre las aplicaciones, la API y la base de datos.

```text
                 HOLOKAI
                    |
          +---------+---------+
          |                   |
     APP MÓVIL           APP DESKTOP
          |                   |
          +---------+---------+
                    |
                 API REST
                    |
                BASE DE DATOS
```

Esta estructura permite mantener separadas las interfaces de usuario y la lógica de comunicación con los datos, facilitando el mantenimiento y la evolución del proyecto.

## 📂 Estructura del repositorio

```text
HOLOKAI/
│
├── API/
│   └── Código y archivos de la API REST
│
├── App/
│   ├── APP DESKTOP/
│   │   └── README.md
│   │
│   └── APP MOVIL/
│       └── README.md
│
├── BBDD/
│   └── DOCUMENTACION BBDD.pdf
│
├── DOCUMENTACION/
│   ├── MEMORIA/
│   ├── PRESENTACION/
│   └── PRUEBAS/
│
├── resources/
│
├── SDD/
│   ├── AGENTS.md
│   ├── api.md
│   ├── architecture.md
│   ├── constitution.md
│   ├── data-dictionary.md
│   ├── data-model.md
│   ├── database.md
│   ├── spec.md
│   └── technologies.md
│
├── LINK FIGMA.txt
│
└── README.md
```

### Descripción de los directorios

| Directorio | Descripción |
|---|---|
| `API/` | Contiene el desarrollo de la API REST. |
| `App/` | Agrupa las aplicaciones móvil y de escritorio. |
| `BBDD/` | Incluye la documentación relacionada con la base de datos. |
| `DOCUMENTACION/` | Contiene la memoria, presentación y pruebas del proyecto. |
| `resources/` | Recursos utilizados durante el desarrollo. |
| `SDD/` | Documentación de especificaciones, arquitectura, datos y tecnologías. |

## 💻 Tecnologías

Las tecnologías utilizadas en el desarrollo se encuentran detalladas en el documento [`SDD/technologies.md`](SDD/technologies.md).

El proyecto se organiza en los siguientes componentes:

- Aplicación móvil.
- Aplicación de escritorio.
- API REST.
- Sistema gestor de bases de datos.
- Herramientas de diseño y prototipado.

## 📱 Aplicaciones

### Aplicación móvil

Aplicación orientada a los clientes de HOLOKAI, diseñada para ofrecer acceso a las funcionalidades de la tienda desde dispositivos móviles.


### Aplicación de escritorio

Aplicación orientada a la administración de HOLOKAI, destinada a facilitar la gestión interna de la plataforma.


## 📚 Documentación

El proyecto cuenta con documentación técnica organizada mediante la metodología **Schema-Driven Development (SDD)**.

Los documentos principales son:

| Documento | Contenido |
|---|---|
| [spec.md](SDD/spec.md) | Especificación de los requisitos y funcionalidades del sistema. |
| [architecture.md](SDD/architecture.md) | Arquitectura general del proyecto. |
| [api.md](SDD/api.md) | Diseño y documentación de la API REST. |
| [database.md](SDD/database.md) | Diseño y estructura de la base de datos. |
| [data-dictionary.md](SDD/data-dictionary.md) | Descripción de los campos y datos. |
| [data-model.md](SDD/data-model.md) | Modelo de datos. |
| [technologies.md](SDD/technologies.md) | Tecnologías utilizadas. |
| [constitution.md](SDD/constitution.md) | Principios y reglas del proyecto. |
| [AGENTS.md](SDD/AGENTS.md) | Instrucciones y criterios de desarrollo. |

También se incluye documentación adicional en la carpeta `DOCUMENTACION/`, junto con la documentación de la base de datos en `BBDD/`.

## 🎨 Diseño del proyecto

El diseño y prototipado de las interfaces se ha realizado en Figma.

🔗 [Acceder al diseño de HOLOKAI](LINK FIGMA.txt)

## 👥 Proyecto

HOLOKAI es un proyecto académico desarrollado como parte del ciclo formativo de **Desarrollo de Aplicaciones Multiplataforma (DAM)**.

Su desarrollo abarca diferentes fases del ciclo de vida del software: análisis de requisitos, diseño de interfaces, modelado de datos, desarrollo de servicios, integración y pruebas.

---

**HOLOKAI · Anime, manga & Japanese culture.**