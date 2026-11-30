# Tareas del proyecto HOLOKAI

## 1. Introducción

Este documento recoge la planificación y distribución de las tareas necesarias para desarrollar el sistema HOLOKAI.

Las tareas se organizan por áreas de trabajo y componentes del sistema, permitiendo identificar las funcionalidades que deben implementarse, las actividades necesarias para completarlas y su estado de desarrollo.

El objetivo es facilitar la organización del equipo, realizar un seguimiento del progreso y comprobar que todos los requisitos del proyecto quedan cubiertos.

## 2. Estados de las tareas

Para realizar el seguimiento del desarrollo se utilizarán los siguientes estados:

| Estado | Descripción |
|---|---|
| Pendiente | La tarea todavía no ha comenzado. |
| En progreso | La tarea se encuentra actualmente en desarrollo. |
| Completada | La tarea ha sido desarrollada y comprobada. |
| En revisión | La tarea está pendiente de revisión o validación. |

## 3. Tareas generales del proyecto

| ID | Tarea | Descripción | Estado |
|---|---|---|---|
| GEN-01 | Análisis de requisitos | Identificar las funcionalidades y necesidades del sistema. | Completada |
| GEN-02 | Diseño de arquitectura | Definir la estructura general y la comunicación entre componentes. | Completada |
| GEN-03 | Diseño de base de datos | Definir las entidades y relaciones de la base de datos. | Completada |
| GEN-04 | Organización del equipo | Distribuir las responsabilidades entre los integrantes. | Completada |
| GEN-05 | Integración de componentes | Coordinar la integración de Android, escritorio y backend. | Pendiente |
| GEN-06 | Validación general | Comprobar el funcionamiento conjunto del sistema. | Pendiente |

## 4. Tareas del backend y API REST

El backend se desarrolla mediante Python y FastAPI. Su responsabilidad es proporcionar los servicios que utilizarán las aplicaciones cliente.

### 4.1. Configuración inicial

| ID | Tarea | Descripción | Estado |
|---|---|---|---|
| API-01 | Configuración del proyecto | Preparar la estructura y el entorno de FastAPI. | Completada |
| API-02 | Configuración general | Definir los parámetros de configuración del backend. | Completada |
| API-03 | Conexión con la base de datos | Preparar la conexión con la base de datos de HOLOKAI. | En revisión |

### 4.2. Gestión de usuarios

| ID | Tarea | Descripción | Estado |
|---|---|---|---|
| USR-01 | Registro de usuarios | Implementar el endpoint de alta de usuarios. | Completada |
| USR-02 | Consulta de usuarios | Implementar la consulta de información de usuarios. | Completada |
| USR-03 | Actualización de perfiles | Permitir modificar los datos de los usuarios. | Completada |
| USR-04 | Desactivación de usuarios | Permitir desactivar cuentas sin eliminarlas físicamente. | Completada |
| USR-05 | Protección de contraseñas | Gestionar las contraseñas de forma segura. | Completada |
| USR-06 | Autenticación | Implementar los mecanismos de inicio de sesión. | Pendiente de validar |

### 4.3. Catálogo de productos y categorías

| ID | Tarea | Descripción | Estado |
|---|---|---|---|
| CAT-01 | Gestión de categorías | Implementar los endpoints de consulta y gestión de categorías. | Completada |
| CAT-02 | Gestión de productos | Implementar las operaciones del catálogo de productos. | Completada |
| CAT-03 | Gestión de imágenes | Implementar la gestión de imágenes asociadas a productos. | Completada |
| CAT-04 | Validación de productos | Comprobar los datos y relaciones de los productos. | Completada |

### 4.4. Gestión de carritos

| ID | Tarea | Descripción | Estado |
|---|---|---|---|
| CRT-01 | Modelo de carritos | Definir los esquemas de datos de los carritos. | Pendiente |
| CRT-02 | Router de carritos | Implementar los endpoints de gestión de carritos. | Pendiente |
| CRT-03 | Modelo de elementos | Definir los esquemas de los elementos del carrito. | Pendiente |
| CRT-04 | Router de elementos | Implementar las operaciones sobre los elementos del carrito. | Pendiente |
| CRT-05 | Validación de carritos | Comprobar las relaciones y restricciones correspondientes. | Pendiente |

## 5. Tareas de la aplicación Android

La aplicación Android se desarrollará mediante Java y Android Studio. Estará destinada a proporcionar a los usuarios una interfaz móvil para acceder a las funcionalidades de HOLOKAI.

| ID | Tarea | Descripción | Estado |
|---|---|---|---|
| AND-01 | Configuración del proyecto | Crear y configurar el proyecto Android. | Pendiente |
| AND-02 | Diseño de navegación | Definir la estructura de navegación de la aplicación. | Pendiente |
| AND-03 | Diseño de interfaz | Implementar los componentes visuales y las pantallas. | Pendiente |
| AND-04 | Registro de usuarios | Implementar la interfaz de registro. | Pendiente |
| AND-05 | Inicio de sesión | Implementar la autenticación desde la aplicación. | Pendiente |
| AND-06 | Perfil de usuario | Mostrar y permitir modificar los datos del perfil. | Pendiente |
| AND-07 | Consulta del catálogo | Mostrar los productos disponibles. | Pendiente |
| AND-08 | Consulta de categorías | Permitir navegar por las categorías. | Pendiente |
| AND-09 | Gestión del carrito | Permitir añadir, consultar, modificar y retirar productos del carrito. | Pendiente |
| AND-10 | Integración con la API | Conectar las pantallas con los endpoints del backend. | Pendiente |
| AND-11 | Gestión de errores | Mostrar mensajes adecuados ante errores de conexión o validación. | Pendiente |
| AND-12 | Pruebas de Android | Comprobar el funcionamiento de las pantallas y funcionalidades. | Pendiente |

## 6. Tareas de la aplicación de escritorio

La aplicación de escritorio se desarrollará mediante C# y Windows Forms. Su finalidad será proporcionar un panel de administración para gestionar los recursos y la información del sistema.

| ID | Tarea | Descripción | Estado |
|---|---|---|---|
| DES-01 | Configuración del proyecto | Crear y configurar el proyecto Windows Forms. | Pendiente |
| DES-02 | Diseño de interfaz | Definir la estructura visual del panel. | Pendiente |
| DES-03 | Navegación administrativa | Implementar el acceso a las distintas secciones. | Pendiente |
| DES-04 | Autenticación administrativa | Implementar el acceso restringido al panel. | Pendiente |
| DES-05 | Gestión de usuarios | Consultar y administrar las cuentas de usuario. | Pendiente |
| DES-06 | Gestión de categorías | Consultar y administrar las categorías. | Pendiente |
| DES-07 | Gestión de productos | Consultar, crear, modificar y administrar productos. | Pendiente |
| DES-08 | Gestión de imágenes | Administrar las imágenes asociadas a productos. | Pendiente |
| DES-09 | Integración con la API | Conectar las distintas secciones con el backend. | Pendiente |
| DES-10 | Gestión de errores | Gestionar errores de conexión y respuestas de la API. | Pendiente |
| DES-11 | Pruebas del panel | Comprobar las operaciones y la navegación. | Pendiente |

## 7. Tareas de integración

Estas tareas permitirán comprobar que los distintos componentes trabajan correctamente de forma conjunta.

| ID | Tarea | Descripción | Estado |
|---|---|---|---|
| INT-01 | Integración Android-API | Conectar la aplicación móvil con los endpoints. | Pendiente |
| INT-02 | Integración escritorio-API | Conectar el panel de administración con los endpoints. | Pendiente |
| INT-03 | Validación de respuestas | Comprobar el tratamiento de las respuestas JSON. | Pendiente |
| INT-04 | Gestión de sesiones | Comprobar el funcionamiento de la autenticación en los clientes. | Pendiente |
| INT-05 | Consistencia de datos | Verificar que los cambios realizados se reflejan correctamente en las aplicaciones. | Pendiente |

## 8. Tareas de pruebas y calidad

| ID | Tarea | Descripción | Estado |
|---|---|---|---|
| TEST-01 | Pruebas de endpoints | Comprobar individualmente las operaciones de la API. | En progreso |
| TEST-02 | Pruebas de validación | Verificar el rechazo de datos incorrectos. | En progreso |
| TEST-03 | Pruebas de autenticación | Comprobar el acceso y las restricciones de usuarios. | Pendiente |
| TEST-04 | Pruebas de Android | Validar las funcionalidades de la aplicación móvil. | Pendiente |
| TEST-05 | Pruebas de escritorio | Validar las funcionalidades del panel administrativo. | Pendiente |
| TEST-06 | Pruebas de integración | Comprobar la comunicación entre todos los componentes. | Pendiente |
| TEST-07 | Pruebas de seguridad | Revisar la protección de datos y los permisos. | Pendiente |

## 9. Tareas de documentación

| ID | Tarea | Descripción | Estado |
|---|---|---|---|
| DOC-01 | Planificación técnica | Documentar la arquitectura y el plan de desarrollo. | Completada |
| DOC-02 | Planificación de tareas | Documentar las tareas y su seguimiento. | En progreso |
| DOC-03 | Documentación Android | Describir la aplicación móvil y sus funcionalidades. | Pendiente |
| DOC-04 | Documentación de escritorio | Describir el panel de administración. | Pendiente |
| DOC-05 | Flujos de usuario | Documentar la navegación y los procesos principales. | Pendiente |
| DOC-06 | Diseño de interfaz | Documentar los criterios visuales del sistema. | Pendiente |
| DOC-07 | Uso de inteligencia artificial | Registrar las herramientas de IA utilizadas, si corresponde. | Pendiente |

## 10. Criterios de finalización

Una tarea se considerará completada cuando:

- Se haya implementado la funcionalidad correspondiente.
- Se hayan realizado las comprobaciones necesarias.
- No presente errores conocidos que impidan su funcionamiento.
- Se haya integrado correctamente con los componentes relacionados, cuando corresponda.
- Se haya actualizado su estado en este documento.

## 11. Consideraciones finales

La distribución de tareas descrita en este documento sirve como referencia para organizar el desarrollo de HOLOKAI y realizar un seguimiento de su evolución.

Los estados podrán actualizarse durante el proyecto conforme se vayan completando las actividades.

La asignación definitiva de responsables, fechas y prioridades se realizará de acuerdo con la organización interna del equipo y el calendario establecido.