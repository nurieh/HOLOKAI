# HOLOKAI — guía de ejecución y verificación

## Entregables

- `ANDROID/HOLOKAI.apk`: APK Android generado desde el proyecto móvil.
- `DESKTOP/Final/`: publicación Release Windows x64 autocontenida actual. Iniciar con `Holokai.Admin.exe`.
- La API y MySQL se ejecutan por separado. No se incluyen credenciales ni archivos `.env`.

## Arranque

Configure la API localmente con las credenciales de la base de datos que vaya a utilizar y arránquela desde `API`:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

La aplicación Android en emulador apunta a `http://10.0.2.2:8000`; Desktop apunta a `http://127.0.0.1:8000`. Hace falta una cuenta ADMIN válida en la base configurada para entrar en Desktop. No hay credenciales predeterminadas.

## Seed aislado de demostración

`API/seed_demo_data.py` y `API/bootstrap_admin.py` solo se ejecutan con `API/.env.mysql-test`, `APP_ENV=test`, `DB_NAME=holokai_test` y el usuario dedicado `holokai_test_api`. Verifican esas opciones antes de crear la conexión y comprueban `SELECT DATABASE()` antes de escribir. No copies valores de `API/.env` a este archivo ni apuntes estos scripts a `holokai`.

La cuenta MySQL actual no dispone de permisos para `holokai_test`; la inicialización de datos y la prueba MySQL real están pendientes hasta que un administrador configure la base y los permisos según [`API/tests/mysql/README.md`](../../API/tests/mysql/README.md). No se ha ejecutado ninguna escritura MySQL durante esta preparación.

El seed mantenido por código define 29 productos, 5 eventos, 6 resultados, 8 clientes ficticios, direcciones y 12 pedidos con líneas y pagos. Sin un ADMIN en `holokai_test`, crea catálogo y pedidos y deja los eventos/resultados pendientes. La prueba automática valida seed, relaciones y repetición en SQLite en memoria; esto no equivale a comprobar esos registros en MySQL ni en ambas interfaces.

## Verificaciones registradas

- API: suite automatizada con SQLite en memoria; consulta el resultado de la última ejecución en el informe de entrega del repositorio.
- MySQL: no verificado en esta entrega; `holokai_test` y sus credenciales/permisos aún deben prepararse.
- Android y Desktop: consultar los resultados de compilación de la entrega. Los flujos manuales completos y las operaciones contra una instancia real de API/MySQL requieren una configuración local y siguen pendientes si no se han probado expresamente.


## Resultado de la última preparación (13/12/2026)

- API: **17/17 pruebas correctas** con SQLite temporal, incluyendo seed repetible y protecciones de destino. No acredita integración MySQL.
- Dataset de demo disponible en código: **29 productos, 5 eventos, 6 resultados, 8 clientes y 12 pedidos**. Probado en SQLite temporal, no insertado en MySQL.
- `holokai_test`: configuración local segura; conexión de lectura rechazada por MySQL (`Access denied` para el usuario dedicado). Faltan credenciales/permisos. `holokai` no se modificó.
- Android: `assembleDebug` correcto y APK actualizado en esta carpeta. No se pudo hacer prueba en emulador: `adb` no está disponible.
- Desktop: publicación Release x64 autocontenida y arranque comprobado en `DESKTOP/Final/Holokai.Admin.exe`. Los flujos autenticados requieren una API y una cuenta configuradas localmente.
