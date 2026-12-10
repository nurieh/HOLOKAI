# Guía para trabajar en HOLOKAI

Esta guía explica cómo orientarse en el proyecto y cómo ejecutar su backend. Está escrita para personas que todavía no conocen la estructura del repositorio.

## 1. ¿Qué es HOLOKAI?

HOLOKAI es un proyecto que incluye una API REST. Una API permite que otras partes de una aplicación —por ejemplo, una página web— soliciten o modifiquen información.

El backend está desarrollado con Python y FastAPI, y se encuentra dentro de la carpeta `API/`.

## 2. Carpetas y archivos principales

La carpeta principal del repositorio es la que contiene `README.md`, `API/` y `.git/`.

Dentro de `API/`:

- `run.py`: inicia el servidor de desarrollo.
- `requirements.txt`: lista las dependencias de Python necesarias para el backend.
- `app/main.py`: crea la aplicación FastAPI y registra las rutas.
- `app/routers/`: contiene los endpoints, es decir, las direcciones y operaciones disponibles en la API.
- `app/schemas/`: define y valida la estructura de los datos que recibe y devuelve la API.
- `app/models/`: contiene modelos de datos de SQLAlchemy.
- `app/database/`: contiene la configuración de la conexión a la base de datos.
- `app/core/`: contiene configuración general, incluida la relacionada con seguridad.

Los archivos `.py` contienen código Python. Los archivos `.md`, como este, contienen documentación.

## 3. Preparar el proyecto por primera vez

Antes de arrancar el backend, comprueba que tienes Python instalado. Abre una terminal en la carpeta principal del repositorio y entra en `API`:

```powershell
cd API
```

Crea un entorno virtual para instalar las dependencias del proyecto de forma aislada:

```powershell
python -m venv .venv
```

Activa el entorno virtual en PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instala las dependencias:

```powershell
pip install -r requirements.txt
```

Si PowerShell indica que no encuentra `python` o `pip`, comprueba la instalación de Python y que está disponible desde la terminal.

## 4. Configuración necesaria

La API requiere valores de configuración desde variables de entorno:

- `SECRET_KEY`, utilizada en `app/core/config.py`.
- `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` y `DB_NAME`, utilizadas para construir el motor MySQL en `app/database/connection.py` (también se admite `DATABASE_URL`).

Pide al equipo los valores adecuados para trabajar. No inventes credenciales ni uses datos reales de otras personas.

Puedes guardar la configuración local en un archivo `.env` dentro de `API/`, si esa es la forma acordada por el equipo. No subas ese archivo a Git si contiene claves o contraseñas. Si necesitáis compartir un ejemplo, utilizad valores ficticios y un nombre como `.env.example`.

## 5. Arrancar el backend

Con la terminal situada dentro de `API/` y el entorno virtual activado, ejecuta:

```powershell
python run.py
```

Si el servidor se inicia correctamente, normalmente estará disponible en:

- API: `http://127.0.0.1:8000`
- Documentación interactiva: `http://127.0.0.1:8000/docs`
- Estado del servicio: `http://127.0.0.1:8000/health`

Para detenerlo, vuelve a la terminal donde está ejecutándose y pulsa `Ctrl+C`.

## 6. Cómo se organiza una petición

Cuando un cliente utiliza la API, normalmente ocurre lo siguiente:

1. Envía una petición HTTP a una dirección de la API.
2. FastAPI la dirige al endpoint definido en `app/routers/`.
3. El esquema correspondiente de `app/schemas/` valida los datos, cuando la ruta utiliza uno.
4. El endpoint realiza la operación usando el almacenamiento que tenga implementado.
5. La API devuelve una respuesta HTTP.

La documentación interactiva en `/docs` permite consultar las rutas disponibles y probar algunas peticiones.

## 7. Antes de modificar código

Antes de empezar una tarea:

1. Lee la descripción de la tarea y localiza los archivos relacionados.
2. Comprueba la rama y los cambios existentes con:

   ```powershell
   git branch --show-current
   git status
   ```

3. No borres ni sobrescribas cambios que pertenezcan a otra tarea o a otro integrante.
4. Mantén cada responsabilidad en su carpeta: rutas en `app/routers/`, esquemas en `app/schemas/`, modelos en `app/models/` y configuración de base de datos en `app/database/`.
5. Comprueba el comportamiento real del código antes de documentarlo. Distingue las funciones implementadas de las pendientes.
6. Si cambias la estructura, los comandos o las tecnologías, actualiza también la documentación afectada.

## 8. Datos y almacenamiento

Las rutas de API usan SQLAlchemy y la base de datos configurada; sin URL MySQL las rutas `/api/` responden 503. La suite automatizada emplea SQLite en memoria solo como base de pruebas. El esquema se carga desde `DOCUMENTACION/MEMORIA/holokai_database.sql`; SQLAlchemy no crea ni migra el esquema de producción automáticamente.

Antes de cambiar o describir el almacenamiento de una función, revisa el router correspondiente y confirma qué archivo o servicio usa. No supongas que todos los datos se guardan en MySQL.

## 9. Trabajo en equipo e integración

Cada integrante puede desarrollar una parte del proyecto por separado. Cuando se juntan los trabajos, una persona del equipo revisa que las partes funcionen correctamente en conjunto. Si aparecen errores o incompatibilidades, se corrigen antes de considerar integrado el trabajo.

Al preparar cambios para Git:

1. Revisa `git status`.
2. Añade solo los archivos que pertenecen a tu tarea.
3. Comprueba de nuevo qué se incluirá antes de crear el commit.

Por ejemplo, para añadir únicamente los documentos de proyecto desde la carpeta principal:

```powershell
git add README.md AGENTS.md architecture.md constitution.md technologies.md
git status
```

No uses `git add .` sin revisar antes la lista de cambios, porque podría incluir archivos de otra tarea.

## 10. Documentación relacionada

- `README.md`: presenta el proyecto y explica cómo empezar.
- `AGENTS.md`: da instrucciones prácticas para trabajar en el repositorio.
- `constitution.md`: recoge los principios acordados para HOLOKAI.
- `architecture.md`: explica cómo está organizada y cómo funciona técnicamente la aplicación.
- `technologies.md`: enumera las tecnologías del proyecto y su propósito.
