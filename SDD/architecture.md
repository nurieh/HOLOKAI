# Arquitectura de HOLOKAI

## 1. Visión general

HOLOKAI incluye una API REST desarrollada con Python y FastAPI. La API organiza sus endpoints en routers para usuarios, catálogo, direcciones, carritos, favoritos, cupones, pedidos, pagos y eventos.

La aplicación se crea en `API/app/main.py`. Desde ese archivo se registran las rutas y se definen los endpoints generales `/` y `/health`.

## 2. Estructura del backend

```text
API/
├── app/
│   ├── core/        # Configuración general y de seguridad
│   ├── database/    # Conexión y configuración de la base de datos
│   ├── models/      # Modelos de datos de SQLAlchemy
│   ├── routers/     # Endpoints organizados por recurso
│   ├── schemas/     # Validación de los datos de entrada y respuesta
│   └── main.py      # Creación de la aplicación y registro de rutas
├── requirements.txt # Dependencias del backend
└── run.py           # Inicio del servidor de desarrollo
```

### Responsabilidad de cada parte

- **`app/main.py`** crea la aplicación FastAPI y registra las rutas disponibles.
- **`app/routers/`** contiene las operaciones de la API, como consultar, crear, modificar o eliminar recursos.
- **`app/schemas/`** define la forma y las validaciones de los datos que recibe y devuelve la API.
- **`app/models/`** está creado, pero no contiene modelos de las tablas del SQL.
- **`app/database/`** configura el motor y las sesiones SQLAlchemy; los routers actuales no las utilizan.
- **`app/core/`** contiene configuración general, incluida la configuración relacionada con la clave secreta.
- **`run.py`** inicia el servidor de desarrollo con Uvicorn.

## 3. Recorrido de una petición

1. Un cliente envía una petición HTTP a un endpoint de la API.
2. FastAPI dirige la petición al endpoint correspondiente, definido en `app/routers/`.
3. Si la ruta usa un esquema, Pydantic valida los datos de entrada y estructura la respuesta.
4. La ruta procesa la operación y consulta o modifica el almacenamiento que tenga implementado.
5. FastAPI devuelve una respuesta HTTP al cliente.

## 4. Rutas de la API

La aplicación registra los routers desde `app/main.py`. La lista vigente de rutas se mantiene en `api.md`; los archivos OpenAPI guardados en `API/docs/` no reflejan todos los routers registrados.

Las rutas de la API se agrupan bajo el prefijo `/api/v1`. Los endpoints generales `/` y `/health` se definen directamente en `app/main.py`.

## 5. Almacenamiento de datos actual

El proyecto configura una conexión con MySQL mediante SQLAlchemy y PyMySQL. La configuración de conexión está en `app/database/connection.py`, y utiliza variables de entorno para los datos de conexión.

Las rutas no utilizan MySQL actualmente:

- FastAPI aplica una sesión SQLAlchemy y una transacción por petición. Los routers leen y escriben en las 17 tablas MySQL del esquema fuente.
- Los clientes Android y WinForms consumen la API; no tienen conexión directa a MySQL.
- `app/models/` no contiene modelos de las 17 tablas descritas en el SQL.

Por este motivo, las rutas actuales no tienen persistencia. El script SQL describe 17 tablas, pero la conexión no está integrada en los endpoints.

## 6. Configuración y seguridad

La configuración relacionada con la aplicación y la clave secreta se encuentra en `app/core/config.py`. La clave `SECRET_KEY` debe proporcionarse mediante una variable de entorno. Los secretos y credenciales no deben escribirse directamente en el código ni incluirse en el repositorio.

La conexión a la base de datos también utiliza variables de entorno, cuya configuración se encuentra en `app/database/connection.py`.

## 7. Alcance de esta documentación

Este documento describe la estructura y el comportamiento que se observan actualmente en el código. Las mejoras futuras deben añadirse aquí cuando el equipo las haya acordado, diferenciándolas de las funciones ya implementadas.
