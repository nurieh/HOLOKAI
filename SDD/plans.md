# Planificación técnica del proyecto HOLOKAI

## 1. Introducción

Este documento describe la planificación técnica para el desarrollo del sistema HOLOKAI, estableciendo su arquitectura general, las tecnologías que se utilizarán, las fases de desarrollo y los procedimientos previstos para garantizar la correcta implementación e integración de sus componentes.

HOLOKAI está compuesto por tres elementos principales: una aplicación móvil para dispositivos Android, una aplicación de escritorio destinada a la administración del sistema y un backend que proporciona los servicios y la comunicación con la base de datos.

El objetivo principal es desarrollar un sistema modular, organizado y mantenible, en el que las distintas aplicaciones puedan trabajar de forma conjunta mediante una API REST centralizada.

## 2. Objetivos del desarrollo

Los principales objetivos técnicos del proyecto son:

- Desarrollar una aplicación Android que permita a los usuarios acceder a las funcionalidades de HOLOKAI.
- Implementar una aplicación de escritorio para gestionar y administrar los recursos del sistema.
- Desarrollar un backend centralizado que gestione la lógica de negocio y las operaciones sobre la base de datos.
- Proporcionar una API REST que permita la comunicación entre las aplicaciones cliente y el servidor.
- Garantizar la integridad y consistencia de los datos almacenados.
- Implementar mecanismos de autenticación y control de acceso.
- Facilitar el mantenimiento y la ampliación futura del sistema mediante una arquitectura modular.

## 3. Arquitectura general del sistema

HOLOKAI seguirá una arquitectura cliente-servidor de tres capas, separando las interfaces de usuario, la lógica de negocio y el almacenamiento de datos.

### 3.1. Capa de presentación

Está formada por las dos aplicaciones cliente:

**Aplicación Android**
- Desarrollada mediante Android Studio y Java.
- Orientada a dispositivos móviles Android.
- Permitirá a los usuarios interactuar con las funcionalidades del sistema.
- Se comunicará con el backend mediante peticiones HTTP a la API REST.

**Aplicación de escritorio**
- Desarrollada en C# mediante Windows Forms (WinForms).
- Orientada a la administración del sistema desde equipos Windows.
- Proporcionará una interfaz gráfica para realizar las operaciones administrativas.
- Consumirá los servicios proporcionados por el backend.

### 3.2. Capa de lógica de negocio

Esta capa estará implementada mediante Python y FastAPI.

Será responsable de:
- Gestionar las peticiones recibidas desde las aplicaciones cliente.
- Validar los datos enviados mediante los esquemas correspondientes.
- Ejecutar las operaciones y reglas de negocio.
- Gestionar la autenticación y los permisos de acceso.
- Consultar y modificar la información de la base de datos.
- Devolver respuestas estructuradas en formato JSON.

La API estará organizada mediante routers y schemas, separando las distintas funcionalidades para facilitar su mantenimiento y ampliación.

### 3.3. Capa de datos

Esta capa estará formada por la base de datos SQL de HOLOKAI.

Se encargará del almacenamiento persistente de la información del sistema, incluyendo las entidades necesarias para gestionar usuarios, productos, categorías, imágenes y carritos, entre otras.

El backend será el único componente encargado de comunicarse directamente con la base de datos. Las aplicaciones cliente no realizarán consultas SQL directas.

### 3.4. Esquema de arquitectura

El funcionamiento general del sistema seguirá la siguiente estructura:

```text
       APLICACIÓN ANDROID
       Android Studio / Java
                |
                | HTTP / JSON
                |
                v
       +-------------------+
       |                   |
       |    API REST       |
       |    FastAPI        |
       |    Python         |
       |                   |
       +-------------------+
                ^
                |
                | HTTP / JSON
                |
       APLICACIÓN ESCRITORIO
          C# / WinForms

                |
                v
       +-------------------+
       |   BASE DE DATOS   |
       |      HOLOKAI      |
       |       SQL         |
       +-------------------+
```

Ambas aplicaciones utilizarán los mismos servicios del backend, permitiendo centralizar las operaciones y mantener la coherencia de la información.

## 4. Tecnologías y herramientas

Para el desarrollo del proyecto se utilizarán las siguientes tecnologías:

| Componente | Tecnología | Finalidad |
|---|---|---|
| Aplicación móvil | Java | Desarrollo de la aplicación Android |
| Entorno Android | Android Studio | Desarrollo y pruebas de la aplicación móvil |
| Aplicación de escritorio | C# | Desarrollo del panel de administración |
| Interfaz de escritorio | Windows Forms | Construcción de las interfaces gráficas |
| Backend | Python | Implementación de la lógica del servidor |
| Framework backend | FastAPI | Desarrollo de la API REST |
| Base de datos | SQL | Almacenamiento persistente |
| Comunicación | HTTP / JSON | Intercambio de información entre aplicaciones y API |
| Documentación API | Swagger / OpenAPI | Consulta y comprobación de endpoints |

La selección de estas tecnologías permite separar las responsabilidades de cada componente y facilita su desarrollo independiente.

## 5. Organización del desarrollo

El desarrollo se organizará en diferentes módulos funcionales para facilitar la distribución del trabajo y la integración de los componentes.

### 5.1. Backend y API REST

Se desarrollará una API centralizada que proporcionará los servicios necesarios para las aplicaciones cliente.

Los principales módulos funcionales contemplados son:

- Gestión de usuarios: registro, inicio de sesión, consulta y modificación de perfiles.
- Gestión del catálogo: administración y consulta de productos.
- Gestión de categorías: organización y clasificación de los productos.
- Gestión de imágenes: asociación y consulta de imágenes de productos.
- Gestión de carritos: creación y consulta de carritos de compra.
- Gestión de elementos del carrito: incorporación, modificación y eliminación de productos del carrito.

Se podrán incorporar otros módulos en función de los requisitos definitivos del proyecto.

### 5.2. Aplicación Android

Se desarrollará una aplicación móvil destinada a los usuarios del sistema.

Se implementarán las pantallas necesarias para acceder a las funcionalidades disponibles, incluyendo los mecanismos de navegación, la gestión de sesiones y la comunicación con la API.

La aplicación utilizará las respuestas del backend para mostrar y actualizar la información.

### 5.3. Aplicación de escritorio

Se desarrollará un panel de administración mediante C# y Windows Forms.

Su finalidad será proporcionar una interfaz gráfica desde la que gestionar las funcionalidades administrativas del sistema.

Las operaciones se realizarán mediante peticiones a la API REST, evitando el acceso directo a la base de datos.

## 6. Fases de desarrollo

El proyecto se organizará en las siguientes fases:

### Fase 1. Análisis de requisitos

- Identificación de las necesidades del sistema.
- Definición de las funcionalidades principales.
- Identificación de los distintos tipos de usuarios.
- Estudio de los requisitos de las aplicaciones cliente.
- Definición de los requisitos de la base de datos.

### Fase 2. Diseño de la arquitectura y base de datos

- Definición de la arquitectura cliente-servidor.
- Diseño y revisión del modelo de datos.
- Establecimiento de las relaciones entre entidades.
- Definición de los mecanismos de comunicación entre componentes.
- Organización de la estructura del backend.

### Fase 3. Desarrollo del backend

- Configuración del entorno de desarrollo.
- Implementación de la conexión con la base de datos.
- Desarrollo de los schemas y routers.
- Implementación de los endpoints.
- Desarrollo de los mecanismos de autenticación y autorización.
- Comprobación de las respuestas de la API mediante Swagger.

### Fase 4. Desarrollo de las aplicaciones cliente

- Implementación de la aplicación Android.
- Desarrollo de las interfaces gráficas.
- Implementación del panel de administración con WinForms.
- Integración de las peticiones HTTP.
- Gestión de respuestas y errores procedentes de la API.

### Fase 5. Integración del sistema

- Conexión de la aplicación Android con el backend.
- Conexión de la aplicación de escritorio con el backend.
- Comprobación de las operaciones entre las aplicaciones y la base de datos.
- Verificación de la consistencia de la información.
- Corrección de errores de integración.

### Fase 6. Pruebas y validación

- Pruebas individuales de los endpoints.
- Pruebas de las funcionalidades de Android.
- Pruebas del panel de administración.
- Pruebas de integración entre componentes.
- Comprobación de los permisos y accesos.
- Validación del cumplimiento de los requisitos establecidos.

### Fase 7. Finalización y documentación

- Corrección de los errores detectados.
- Revisión general del sistema.
- Elaboración de la documentación técnica.
- Preparación de la entrega del proyecto.

## 7. Estrategia de comunicación e integración

La comunicación entre las aplicaciones cliente y el backend se realizará mediante una API REST.

Las aplicaciones enviarán peticiones HTTP a los endpoints correspondientes, utilizando JSON para transmitir los datos.

El backend procesará las peticiones, realizará las validaciones necesarias y ejecutará las operaciones correspondientes sobre la base de datos.

Las respuestas se devolverán a las aplicaciones cliente mediante códigos de estado HTTP y estructuras de datos JSON.

Esta estrategia permitirá:

- Mantener independientes las interfaces de usuario y la lógica de negocio.
- Centralizar las operaciones sobre los datos.
- Evitar duplicaciones de lógica entre aplicaciones.
- Facilitar la incorporación de nuevos clientes en el futuro.
- Simplificar las tareas de mantenimiento y actualización.

## 8. Estrategia de pruebas

Se realizarán diferentes tipos de pruebas para comprobar el funcionamiento del sistema.

**Pruebas unitarias:**
Comprobarán individualmente las funciones y componentes del backend y de las aplicaciones.

**Pruebas de integración:**
Verificarán la correcta comunicación entre las aplicaciones cliente, la API y la base de datos.

**Pruebas funcionales:**
Comprobarán que las funcionalidades disponibles cumplen los requisitos definidos.

**Pruebas de validación:**
Verificarán que los datos introducidos por los usuarios cumplen las restricciones establecidas y que el sistema responde correctamente ante datos incorrectos.

**Pruebas de seguridad:**
Comprobarán los mecanismos de autenticación, autorización y protección de las operaciones restringidas.

## 9. Seguridad

La seguridad será un aspecto transversal durante el desarrollo de HOLOKAI.

Se tendrán en cuenta las siguientes medidas:

- Validación de los datos recibidos por el backend.
- Protección de las credenciales de los usuarios.
- Control de acceso a las operaciones restringidas.
- Separación de responsabilidades entre las aplicaciones y el servidor.
- Gestión adecuada de los errores y excepciones.
- Uso de HTTPS en los entornos de despliegue que lo permitan.
- Evitar la exposición de información sensible en las respuestas de la API.

Las operaciones administrativas deberán estar protegidas mediante los mecanismos de autorización correspondientes.

## 10. Mantenimiento y ampliaciones futuras

La arquitectura modular permitirá ampliar el sistema sin necesidad de modificar completamente su estructura.

Entre las posibles mejoras futuras se contemplan:

- Incorporación de nuevas funcionalidades.
- Ampliación del catálogo y sus mecanismos de gestión.
- Mejora de las herramientas administrativas.
- Incorporación de nuevos mecanismos de autenticación.
- Optimización del rendimiento de la API.
- Incorporación de nuevas plataformas cliente.

La separación entre presentación, lógica de negocio y persistencia facilitará estas ampliaciones.

## 11. Resultado esperado

Al finalizar el desarrollo, HOLOKAI dispondrá de un sistema integrado formado por una aplicación Android, una aplicación de escritorio para administración y un backend centralizado.

Ambas aplicaciones podrán utilizar los servicios de la API REST para acceder a las funcionalidades del sistema, mientras que el backend gestionará las operaciones y el acceso a la base de datos.

El resultado será una solución modular y mantenible, preparada para futuras ampliaciones y que permitirá gestionar de forma centralizada la información y las operaciones de HOLOKAI.