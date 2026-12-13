# HOLOKAI Android

Cliente Android Java definido por `SDD/markdowns/android.md`. El proyecto Gradle está en esta carpeta y consume FastAPI mediante HTTP JSON; no conecta directamente con la base de datos.

## Ejecución

Abre esta carpeta en Android Studio con JDK 17+, Android SDK 37 y sincroniza Gradle con el wrapper 9.6. Desde PowerShell puedes ejecutar `./gradlew.bat assembleDebug` (con `ANDROID_HOME` apuntando al SDK). El APK aparece en `app/build/outputs/apk/debug/app-debug.apk`. El emulador Android usa por defecto `http://10.0.2.2:8000`; en Cuenta se puede indicar otra URL (por ejemplo, la IP local del servidor para un dispositivo físico). HTTP sin cifrar solo está habilitado en el manifiesto del build de depuración; los builds normales requieren HTTPS.

## Funcionalidad

El cliente consulta catálogo y categorías, muestra eventos y pedidos, permite registrarse e iniciar/cerrar sesión, guardar favoritos, añadir artículos al carrito y finalizar el pedido con datos de envío y cupón opcional. En Direcciones se pueden crear, editar, elegir como predeterminada y eliminar direcciones. Las rutas privadas envían el token Bearer devuelto por la API.
