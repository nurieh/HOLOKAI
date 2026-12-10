# HOLOKAI

Plataforma TCG formada por API FastAPI con persistencia MySQL, aplicación Android para clientes y panel de administración WinForms. La especificación funcional y los esquemas SDD están en `SDD/`.

## Requisitos

- Python 3.11 o posterior y MySQL 8 o posterior compatible con el script `DOCUMENTACION/MEMORIA/holokai_database.sql`.
- JDK 17 o posterior, Android Studio, Android SDK 37 y Gradle 9.6 para Android (Android Gradle Plugin 9.4.1).
- Windows y .NET 8 SDK para la aplicación de escritorio.

## API

Desde la raíz, crea y activa un entorno Python, instala `API/requirements.txt`, copia `API/.env.example` a `API/.env`, configura `SECRET_KEY` y los valores `DB_*`, y carga el esquema SQL existente en MySQL. Después crea el primer administrador de forma interactiva y arranca el servicio:

```powershell
cd API
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edita .env con las credenciales de un usuario MySQL que pueda usar holokai
# Carga DOCUMENTACION/MEMORIA/holokai_database.sql con una cuenta MySQL administradora
python verify_mysql.py
python seed_admin.py
python run.py
```

Al ejecutar desde `API/`, el servidor escucha en `http://127.0.0.1:8000`; OpenAPI/Swagger en `/docs`, especificación exportada en `API/docs/` y estado en `/health`. Para que un dispositivo físico en la LAN alcance el backend, establece `API_HOST=0.0.0.0` en `.env` y permite ese puerto en el firewall. `API_RELOAD` es falso por defecto. No se incluyen credenciales predeterminadas. Las rutas `/api/` devuelven 503 si falta configuración de base de datos. En producción, sirve FastAPI detrás de un proxy HTTPS, configura secretos y contraseñas propios y no expongas el servidor de desarrollo directamente.

Pruebas automatizadas: instala `API/requirements-dev.txt` y ejecuta `python -m pytest API/test_persistence.py`. La suite usa SQLite en memoria únicamente como base de pruebas; en ejecución real se utiliza MySQL.

## Android

Abre `App/APP MOVIL/` con Android Studio y ejecuta la configuración `app`. Para generar el APK desde PowerShell:

```powershell
cd "App/APP MOVIL"
$env:ANDROID_HOME = "C:\ruta\al\Android\Sdk"
.\gradlew.bat assembleDebug
```

El APK se genera en `app/build/outputs/apk/debug/app-debug.apk`. La URL inicial de API para el emulador Android es `http://10.0.2.2:8000`; en un dispositivo real, configura la IP del equipo que sirve el backend desde Cuenta. HTTP sin TLS solo está permitido en el build `debug`; el build normal requiere HTTPS.

## Administración Windows

```powershell
dotnet run --project "App/APP DESKTOP/Holokai.Admin.csproj"
```

En el inicio de sesión indica la URL de API y una cuenta con rol `ADMIN`. El panel consulta usuarios, productos, categorías, pedidos, eventos y cupones. Gestión por módulos presenta formularios específicos para catálogo, imágenes, pedidos, inventario, eventos/inscripciones/resultados, cupones y cuentas.

## Estructura

- `API/`: FastAPI, modelos SQLAlchemy, rutas y pruebas.
- `App/APP MOVIL/`: aplicación cliente Android Java.
- `App/APP DESKTOP/`: panel Windows Forms en C#.
- `DOCUMENTACION/MEMORIA/holokai_database.sql`: esquema MySQL fuente.
- `SDD/`: especificación, contratos y modelo de datos.
