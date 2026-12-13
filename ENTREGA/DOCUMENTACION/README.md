# HOLOKAI — preparación de la demostración

## Entrega

- `ANDROID/HOLOKAI.apk`: APK Android debug.
- `DESKTOP/`: publicación Windows x64 self-contained; iniciar con `Holokai.Admin.exe`.

La entrega no incluye `.env`, contraseñas ni credenciales. La API y MySQL se ejecutan por separado.

## Estado de datos

El seed ya insertó en la base existente 5 categorías, 10 productos, 2 imágenes remotas y 10 movimientos iniciales de stock. No borró ni modificó filas previas. Una segunda ejecución insertó cero filas de catálogo.

Los 3 torneos necesitan un `created_by` válido; el esquema exige un usuario. Se añadirán automáticamente al volver a ejecutar el seed después del bootstrap del administrador.

Las dos imágenes enlazadas son escaneos de cartas reales de TCGdex: Pikachu Base Set 58 y Charizard Base Set 4. Los demás artículos genéricos no tienen imagen, para evitar asociarles arte ajeno.

## Crear el primer administrador

Desde PowerShell, en una terminal local:

```powershell
Set-Location 'D:\2DAM\PROYECTO GUIADO\HOLOKAI\API'
.\.venv\Scripts\python.exe .\bootstrap_admin.py
```

El comando pide email, contraseña y confirmación; la contraseña se oculta al escribir, debe tener al menos 12 caracteres y se guarda únicamente como hash usando el mismo helper que el registro. La operación usa un bloqueo de MySQL, se niega si ya existe cualquier ADMIN y no cambia una cuenta existente. No hay usuario ni contraseña predeterminados.

El registro público crea solamente CUSTOMER. El bootstrap local es el único procedimiento de primera cuenta ADMIN; no se ha creado un endpoint público de elevación.

## Completar datos y torneos

Después de crear el ADMIN, ejecuta (también es seguro volverlo a ejecutar):

```powershell
.\.venv\Scripts\python.exe .\seed_demo_data.py
```

El seed usa exclusivamente las tablas existentes, conserva las filas que encuentra, usa SKU/nombres estables para evitar duplicados, añade movimientos ENTRY para el stock nuevo y crea tres torneos publicados asociados al ADMIN.

## Iniciar y comprobar la API

Configura `API\.env` localmente con las variables de MySQL y `SECRET_KEY`; nunca copies ese archivo a `ENTREGA`. Si la API ya está escuchando en el puerto 8000, no inicies una segunda instancia. En caso contrario:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Verifica desde otra PowerShell:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
(Invoke-RestMethod http://127.0.0.1:8000/api/v1/categories/).Count
(Invoke-RestMethod http://127.0.0.1:8000/api/v1/products/).Count
(Invoke-RestMethod http://127.0.0.1:8000/api/v1/events/).Count
```

Para volver a comprobar MySQL y pruebas automatizadas:

```powershell
.\.venv\Scripts\python.exe .\verify_mysql.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Ejecutar Android y Desktop

Android en emulador usa `http://10.0.2.2:8000`. Con Android SDK instalado:

```powershell
adb install -r ..\ENTREGA\ANDROID\HOLOKAI.apk
adb shell am start -n es.holokai.app/.MainActivity
```

WinForms usa `http://127.0.0.1:8000`; ejecuta `..\ENTREGA\DESKTOP\Holokai.Admin.exe` e inicia sesión con la cuenta creada en el bootstrap. Ambos clientes consultan el mismo servicio FastAPI y, por tanto, el mismo MySQL.

## Verificación realizada en esta preparación

- Se inspeccionaron las columnas y constraints reales de `users`, `categories`, `products`, `product_images`, `stock_movements` y `events`; no se cambió el esquema.
- Las pruebas de seed y bootstrap pasaron con SQLite temporal: hash correcto, rechazo de segundo ADMIN, claves foráneas/stock e idempotencia.
- MySQL recibió 5 categorías, 10 productos, 2 imágenes y 10 movimientos. `seed_demo_data.py` ejecutado otra vez no añadió filas duplicadas.
- En el estado actual todavía no existe ADMIN y no hay torneos. Tras ejecutar bootstrap, vuelve a ejecutar seed; entonces aparecerán los tres eventos.
- Los GET de productos y categorías se comprobaron con conteos 10 y 5 en MySQL/API. La autenticación positiva, WinForms autenticado y los tres torneos quedan pendientes de la ejecución local del bootstrap porque solo el operador debe elegir el email y secreto.
