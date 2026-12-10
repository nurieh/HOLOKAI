# Tecnologías de HOLOKAI

Este documento describe las tecnologías utilizadas en el proyecto y el papel que desempeña cada una.

## Backend

| Tecnología | Uso en HOLOKAI | Dónde se utiliza |
|---|---|---|
| Python | Lenguaje de programación del backend. | Archivos `.py` dentro de `API/app/`. |
| FastAPI | Framework para crear la API REST y definir sus endpoints. | `API/app/main.py` y `API/app/routers/`. |
| Uvicorn | Servidor que ejecuta la API durante el desarrollo. | `API/run.py`. |
| Pydantic | Define y valida los datos que recibe y devuelve la API. | `API/app/schemas/`. |

## Base de datos

| Tecnología | Uso en HOLOKAI | Dónde se utiliza |
|---|---|---|
| MySQL | Base de datos relacional configurada para el proyecto. | Configuración en `API/app/database/connection.py`. |
| SQLAlchemy | Configura el motor y las sesiones previstas para acceso a datos. | `API/app/database/`; los routers no las usan y `API/app/models/` está vacío. |
| PyMySQL | Conector que permite a SQLAlchemy comunicarse con MySQL. | Dependencia en `API/requirements.txt`. |

## Configuración

| Tecnología | Uso en HOLOKAI | Dónde se utiliza |
|---|---|---|
| `python-dotenv` | Carga variables de configuración desde un archivo `.env`. | `API/app/core/config.py` y `API/app/database/connection.py`. |
| JSON | Formato de intercambio de datos de la API. | Esquemas Pydantic y respuestas de FastAPI. |

## Notas

- Las dependencias del backend aparecen en `API/requirements.txt`.
- La API usa SQLAlchemy con MySQL/PyMySQL y JWT. Android está implementado en Java con Gradle/Android Gradle Plugin; el panel desktop está implementado en C# Windows Forms sobre .NET 8.
- No se indican versiones porque `API/requirements.txt` no las especifica.
- Las herramientas de inteligencia artificial utilizadas durante el desarrollo no forman parte de las tecnologías de ejecución de HOLOKAI.
