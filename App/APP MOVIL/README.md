# 📱 HOLOKAI · Aplicación móvil

Aplicación móvil de **HOLOKAI**, una plataforma de comercio electrónico especializada en anime, manga, cartas TCG y productos relacionados con la cultura japonesa.

Esta aplicación está destinada a los clientes de la tienda y permite acceder a sus funcionalidades desde un dispositivo móvil, ofreciendo una experiencia de navegación y compra adaptada a este tipo de dispositivos.

Forma parte del proyecto general HOLOKAI y se comunica con la API REST para consultar y gestionar la información de la plataforma.

---

## 🎯 Objetivo

El objetivo de la aplicación móvil es proporcionar a los usuarios una forma sencilla e intuitiva de acceder a la tienda, consultar su catálogo y utilizar las diferentes funcionalidades disponibles.

La interfaz está diseñada para dispositivos móviles, teniendo en cuenta la organización de los contenidos, la navegación y la facilidad de uso.

## ✨ Funcionalidades

La aplicación móvil está orientada a la experiencia del cliente e incluye las funcionalidades contempladas en el sistema HOLOKAI:

- **Catálogo de productos:** consulta de los productos disponibles en la tienda.
- **Categorías:** organización de los productos para facilitar su búsqueda.
- **Búsqueda:** localización de productos dentro del catálogo.
- **Favoritos:** acceso a los productos guardados por el usuario.
- **Carrito:** gestión de los productos seleccionados para la compra.
- **Promociones:** consulta de ofertas y promociones.
- **Club:** acceso al apartado relacionado con la comunidad de HOLOKAI.
- **Cuenta de usuario:** acceso a las opciones relacionadas con el perfil del cliente.

## 🏗️ Arquitectura y comunicación

La aplicación móvil forma parte de una arquitectura cliente-servidor.

Su comunicación con el resto del sistema se realiza mediante la API REST, que actúa como intermediaria entre la aplicación y la base de datos.

```text
      APLICACIÓN MÓVIL
             |
             |
          API REST
             |
             |
        BASE DE DATOS
```

La aplicación realiza las peticiones necesarias a la API para obtener o enviar información, evitando acceder directamente a la base de datos.

## 🛠️ Tecnologías

Las tecnologías y herramientas utilizadas en el desarrollo de esta aplicación se detallan en el documento general de tecnologías:

[`SDD/technologies.md`](../../SDD/technologies.md)

La aplicación forma parte de un sistema compuesto por:

- Interfaz móvil.
- Comunicación mediante API REST.
- Intercambio de información en formato JSON.
- Conexión con el sistema de almacenamiento de datos.

## 📂 Organización del proyecto

La aplicación móvil se encuentra dentro del directorio:

```text
HOLOKAI/
└── App/
    └── APP MOVIL/
        └── README.md
```

En este directorio se organiza el desarrollo correspondiente a la aplicación móvil.

## ▶️ Instalación y ejecución

Para ejecutar la aplicación es necesario disponer del entorno de desarrollo y las herramientas correspondientes a las tecnologías utilizadas.

Los pasos concretos de instalación, configuración y ejecución dependerán del entorno de desarrollo del proyecto.

La API REST debe estar disponible y correctamente configurada para que la aplicación pueda comunicarse con el servidor.

## 🔗 Documentación relacionada

- [README general de HOLOKAI](../../README.md)
- [Especificación del sistema](../../SDD/spec.md)
- [Arquitectura del proyecto](../../SDD/architecture.md)
- [Documentación de la API](../../SDD/api.md)
- [Tecnologías utilizadas](../../SDD/technologies.md)
- [Modelo de datos](../../SDD/data-model.md)

---

**HOLOKAI · Aplicación móvil**

