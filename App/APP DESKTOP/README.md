# 🖥️ HOLOKAI · Aplicación de escritorio

Aplicación de escritorio de **HOLOKAI**, una plataforma de comercio electrónico especializada en anime, manga, cartas TCG y productos relacionados con la cultura japonesa.

Esta aplicación está destinada a la administración de la tienda y forma parte del ecosistema de aplicaciones desarrollado para HOLOKAI.

Su objetivo es facilitar la gestión interna de la plataforma mediante una interfaz de escritorio que permite trabajar con la información y las funcionalidades administrativas del sistema.

La aplicación se comunica con la API REST, que centraliza el acceso a los datos y permite mantener la información sincronizada con el resto de componentes del proyecto.

---

## 🎯 Objetivo

El objetivo de la aplicación de escritorio es proporcionar una herramienta de administración que facilite el control y mantenimiento de la tienda.

A diferencia de la aplicación móvil, que está orientada a los clientes, esta aplicación está diseñada para realizar tareas de gestión desde un entorno de escritorio.

## ✨ Funcionalidades

La aplicación de escritorio está orientada a la administración de HOLOKAI.

Sus funcionalidades se organizan en torno a las necesidades de gestión de la plataforma:

- **Gestión de productos:** administración de la información del catálogo.
- **Gestión de categorías:** organización de los productos de la tienda.
- **Gestión de información:** consulta y mantenimiento de los datos del sistema.
- **Gestión de la tienda:** acceso a las herramientas administrativas disponibles.
- **Comunicación con la API:** intercambio de información con el servidor.

## 🏗️ Arquitectura y comunicación

La aplicación de escritorio utiliza una arquitectura cliente-servidor en la que la API REST actúa como intermediaria entre la interfaz y la base de datos.

```text
      APLICACIÓN DESKTOP
              |
              |
           API REST
              |
              |
         BASE DE DATOS
```

Este planteamiento permite separar la interfaz administrativa de la lógica de acceso a los datos y centralizar las operaciones del sistema.

## 🛠️ Tecnologías

Las tecnologías y herramientas utilizadas en el desarrollo de esta aplicación se encuentran documentadas en:

[`SDD/technologies.md`](../../SDD/technologies.md)

El desarrollo forma parte de una arquitectura compuesta por:

- Interfaz de escritorio.
- Comunicación con una API REST.
- Intercambio de información mediante JSON.
- Acceso a los datos a través del servidor.

## 📂 Organización del proyecto

La aplicación de escritorio se encuentra dentro del directorio:

```text
HOLOKAI/
└── App/
    └── APP DESKTOP/
        └── README.md
```

Este directorio contiene la documentación y el desarrollo correspondiente a la aplicación de escritorio.

## ▶️ Instalación y ejecución

Para ejecutar la aplicación es necesario disponer del entorno de desarrollo y las dependencias correspondientes a las tecnologías utilizadas.

La configuración de la API REST es necesaria para permitir la comunicación entre la aplicación de escritorio y el servidor.

Los pasos concretos de instalación, configuración y ejecución se documentarán de acuerdo con el entorno definitivo del proyecto.

## 🔗 Documentación relacionada

- [README general de HOLOKAI](../../README.md)
- [Especificación del sistema](../../SDD/spec.md)
- [Arquitectura del proyecto](../../SDD/architecture.md)
- [Documentación de la API](../../SDD/api.md)
- [Tecnologías utilizadas](../../SDD/technologies.md)
- [Diseño de la base de datos](../../SDD/database.md)
- [Diccionario de datos](../../SDD/data-dictionary.md)

---

**HOLOKAI · Aplicación de escritorio**

