# HOLOKAI — auditoría y seguimiento de finalización

Actualizado: 13-12-2026. Revisión realizada sobre la rama de trabajo existente; no se creó otra rama.

## Continuación visual — 13-12-2026

- Revisadas las 10 capturas disponibles en `DOCUMENTACION/FIGMA` antes de editar. La cobertura de este cambio es **parcial**: Android ahora usa el logotipo de referencia, paleta oscura y navegación inferior con accesos a Inicio, Explorar, Buscar, Pedidos y Perfil; el encabezado conserva accesos a Favoritos y Carrito. Direcciones y Eventos siguen accesibles desde Cuenta. Desktop ahora presenta navegación lateral, tabla oscura y acceso con composición de dos paneles. No se afirma paridad píxel a píxel ni que todas las pantallas de Figma estén implementadas.
- **Compilación Android:** `gradlew.bat assembleDebug` — correcta; APK generado en `App/APP MOVIL/app/build/outputs/apk/debug/app-debug.apk`.
- **Compilación Desktop:** `dotnet build Holokai.Admin.csproj --no-restore` — correcta, 0 advertencias y 0 errores.
- **Pruebas API:** `API/.venv/Scripts/python.exe -m unittest discover -s tests -v` — 13 tests correctos. Los tests de CRUD y demo utilizan SQLite en memoria; no son prueba de integración con MySQL.
- **Intento de `pytest` global:** no ejecutable porque `pytest` no está instalado en Python global; se usó `unittest` del entorno del proyecto.
- **Pruebas visuales/interactivas en dispositivo:** pendientes. No se encontró `adb` disponible, por lo que no se instaló ni recorrió Android en emulador. La compilación Desktop tampoco equivale a una prueba manual de sus controles.
- **MySQL:** no se ejecutó ninguna escritura y no se probó `holokai`. La escritura segura sigue condicionada a preparar `.env.mysql-test` y permisos para `holokai_test`.

## Estado de fases

| Fase | Estado | Evidencia / nota |
|---|---|---|
| 1. Auditoría | IMPLEMENTADO | Inventario de Figma, código, endpoints, base y compilaciones abajo. La inspección visual profunda cubrió cinco frames representativos; no se ha afirmado que los 35 frames se hayan comparado píxel a píxel. |
| 2. Planificación | IMPLEMENTADO | Orden de trabajo y dependencias definidos abajo. |
| 3. Implementación visual | PARCIAL | Se actualizó el marco de navegación móvil y el acceso/dashboard Desktop; las pantallas de contenido todavía difieren sustancialmente de Figma. |
| 4. Funcionalidades | EN PROCESO | Hay funciones base en API y algunas acciones cliente; ahora producto Desktop puede cargar por ID antes de editar. Faltan pantallas, imágenes y flujos completos. |
| 5. API y MySQL | IMPLEMENTADO / PARCIALMENTE PROBADO | ORM conectado a MySQL, 17 tablas visibles y GET reales correctos. Los tests de CRUD no usan MySQL. |
| 6. Integración Android/Desktop/API/MySQL | PENDIENTE | No se han ejecutado los flujos de escritura cruzados en la base real. |
| 7. Pruebas | EN PROCESO | Android compila; Desktop compila; 13 tests pasan en SQLite; health/catálogo MySQL leídos. Falta prueba manual de UI y CRUD real. |
| 8. Finalización | PENDIENTE | Esta checklist se actualizará conforme se implementen y prueben módulos. |

## Inventario Figma

El archivo accesible `JED2XBQNcaIhE7PNj5fpQL` contiene tres páginas principales. Se obtuvieron metadatos de todos sus frames de primer nivel: 13 frames Desktop, 22 Android y 18 grupos de componentes/estados en la página de sistema. Se revisaron capturas y contexto de diseño para Home, Detalle de producto, Finalizar compra, Dashboard y Productos Desktop; también se consultaron sus interacciones. Las capturas son referencias de prototipo, no datos de producción.

### Android

| Pantalla/frame | Implementación encontrada | Estado / diferencia respecto a Figma |
|---|---|---|
| Splash Screen (`5:352`) | Ninguna | PENDIENTE. La app abre directamente el catálogo. |
| Acceso (`4:266`) | Login incrustado en Cuenta | PARCIAL. No replica la pantalla independiente ni el layout. |
| Crear cuenta (`23:8`) | Registro incrustado en Cuenta | PARCIAL. Formulario reducido. |
| Recuperar contraseña (`23:85`) | Ninguna | PENDIENTE. |
| Home (`4:8`) | El catálogo es la pantalla inicial | PARCIAL. Sin cabecera/banners/colecciones/estados y tarjetas de Figma. |
| Explorar (`4:529`) | Listado de nombres de categorías | PARCIAL. Sin navegación, selector o grilla visual del prototipo. |
| Buscar (`112:1069`) | Ninguna | PENDIENTE. |
| Buscar con filtro (`112:2250`) | Ninguna | PENDIENTE. |
| Filtro Buscar (`112:2806`) | Ninguna | PENDIENTE. |
| Detalle producto (`25:589`) | Ninguna; tarjetas del catálogo no abren ficha | PENDIENTE. Faltan galería, características, disponibilidad, cantidad y relacionados. |
| Favoritos (`112:57`) | Botón POST desde el catálogo | PARCIAL. No hay listado, lectura, eliminación ni persistencia visual. |
| Carrito (`17:1101`) | Lee líneas y permite continuar | PARCIAL. Solo muestra IDs/cantidades; faltan precios, imágenes, cambios de cantidad y eliminación/vaciado en la interfaz. |
| Finalizar compra (`112:253`) | Formulario POST checkout desde carrito | PARCIAL. No selecciona direcciones guardadas ni presenta opciones/resumen de envío/pago del diseño. |
| Pedido realizado (`112:602`) | Diálogo de éxito | PARCIAL. No hay pantalla/recibo con respuesta persistida del pedido. |
| Pedidos (`4:528`) | Lista número, estado e importe | PARCIAL. Sin filtros ni navegación a detalle. |
| Detalles pedido (`112:788`) | Ninguna | PENDIENTE. |
| Direcciones (`112:3072`) | Listar/crear/editar/marcar predeterminada/eliminar | PARCIAL. UI genérica; edición y predeterminada combinadas; no reproduce el frame. |
| Notificaciones (`114:5805`) | Ninguna | PENDIENTE. No hay frame equivalente en el código. |
| Perfil (`8:1857`) | Ninguna; Cuenta solo login/registro/logout | PENDIENTE. |
| Preguntas Frecuentes (`114:6190`) | Ninguna | PENDIENTE. |
| Política de privacidad (`114:6395`) | Ninguna | PENDIENTE. |
| Términos y condiciones (`114:6500`) | Ninguna | PENDIENTE. |

Eventos e inscripciones sí existen en el código Android y la API, pero no se encontró un frame de eventos en los 22 frames superiores de la página PROTOTYPE; la interfaz debe mantener la funcionalidad sin inventar una referencia visual.

### Desktop

| Pantalla/frame | Implementación encontrada | Estado / diferencia respecto a Figma |
|---|---|---|
| Splash (`112:5791`) | Ninguna | PENDIENTE. |
| Acceso (`112:5765`) | Login WinForms | PARCIAL. Inicia sesión contra API, pero no coincide en dimensiones/composición con el frame. |
| Dashboard (`112:4932`) | Barra de navegación y DataGridView | PARCIAL. Sin KPIs, gráficas, tablas resumidas ni diseño de sidebar. |
| Pedidos (`112:5232`) | Tabla genérica y formulario para actualizar estado | PARCIAL. No carga ficha/detalles ni filtros. |
| Productos (`112:7736`) | Tabla genérica y campos CRUD separados | PARCIAL. La edición no carga el producto seleccionado; sin búsqueda/filtro/miniaturas/tabla con estilo del diseño. |
| Inventario (`112:6088`) | Formulario que envía movimiento | PARCIAL. Sin consulta/listado de stock y movimientos. |
| Clientes (`112:5852`) | Tabla genérica de usuarios | PARCIAL. Sin búsqueda, perfil ni relaciones. |
| Categorías (`112:6374`) | Formulario crear/editar/desactivar | PARCIAL. No consulta/carga registro previo. |
| Análisis e informes (`112:6565`) | Ninguna | PENDIENTE. |
| Promociones (`112:6827`) | Formulario de cupones | PARCIAL. No lista/carga/gestiona controles como el diseño. |
| Actividad (`112:7002`) | Ninguna | PENDIENTE. |
| Configuración (`112:7126`) | Ninguna | PENDIENTE. |
| Perfil (`112:7262`) | Ninguna | PENDIENTE. |

### Componentes de Figma

La página `DESIGN SYSTEM & LAYOUTS` tiene 18 frames superiores e incluye campos, etiquetas, botones y estados, mensajes, favoritos, filtros, selector de periodos, estrellas, checkbox, envío y pago. El sistema visual inspeccionado usa fondos carbón, paneles oscuros, acento morado, bordes redondeados y tarjetas compactas. Figma tiene componentes/variantes que aún no se han mapeado individualmente a widgets del proyecto.

## Auditoría del repositorio

### Android

- Java nativo, Gradle; un único `MainActivity.java` (38 líneas) crea toda la UI programáticamente. Sin librerías de imágenes ni recursos de layouts; solo `AndroidManifest.xml` y la actividad principal.
- API base por defecto: `http://10.0.2.2:8000`; HTTP claro permitido por manifest.
- Existe GET de productos/categorías, POST favoritos, carrito/checkout, autenticación/registro, direcciones, eventos e historial básico de pedidos. El token y URL viven en memoria y se pierden al recrear/cerrar proceso.
- No se cargan imágenes de API, no hay ficha de producto, filtro/búsqueda, listado de favoritos, detalles de pedido ni perfil editable. No hay estados de carga dedicados, validación local consistente o bloqueo común de botones.
- Las respuestas de error se muestran como texto JSON sin normalizar; la UI de éxito de checkout no presenta ni verifica el recurso persistido.

### Desktop

- WinForms .NET 8; `ApiClient` usa `HttpClient`, bearer token tras login y `127.0.0.1:8000` por defecto. No hay conexión directa a MySQL.
- `DashboardForm` usa una tabla JSON genérica y ofrece navegación limitada. `ManagementForm` tiene formularios de productos/categorías/imágenes/pedidos/stock/eventos/resultados/cupones/usuarios.
- Las acciones llaman a endpoints reales y el formulario de producto ya informa errores detallados; pero campos de edición se dejan vacíos y no se hidratan al seleccionar una fila. Imágenes solo por URL, sin selector, subida ni previsualización. El listado general no incorpora las tablas/paneles diseñados en Figma ni un dashboard estadístico.
- No se encontraron pantallas implementadas para análisis, actividad, configuración o perfil administrativo.

### API y MySQL

- FastAPI inicializa routers con SQLAlchemy y PyMySQL, carga `API/.env`; el archivo no se leyó ni se imprimió. El verificador usa solo `SELECT DATABASE()` e inspección de nombres de tabla.
- Las 17 tablas detectadas: `addresses`, `cart_items`, `carts`, `categories`, `coupon_redemptions`, `coupons`, `event_registrations`, `event_results`, `events`, `favorites`, `order_items`, `orders`, `payments`, `product_images`, `products`, `stock_movements`, `users`.
- La comparación de mappings encontró tres columnas adicionales en MySQL (`addresses.default_user_id`, `carts.active_user_id`, `product_images.main_product_id`). La inspección confirma que son columnas virtuales generadas por el esquema y están detrás de índices únicos para limitar, respectivamente, una dirección predeterminada, un carrito activo y una imagen principal por usuario/producto. El ORM no las escribe; no se modificó esquema.
- Hay routers/modelos SQLAlchemy para esos recursos. El catálogo, categorías y eventos devolvieron HTTP 200 desde la API local y mostraron 20, 5 y 3 registros respectivamente.
- No se verificó CRUD desde clientes contra MySQL ni persistencia post-reinicio. Los 13 tests existentes usan SQLite en memoria; no sustituyen integración real con MySQL.
- El checkout ahora toma un bloqueo `SELECT ... FOR UPDATE` sobre la fila del carrito antes de comprobar `ACTIVE`; el cambio conserva la transacción existente que guarda pedido, stock, movimientos, canje y estado convertido conjuntamente. Test SQLite confirma que un carrito convertido rechaza un segundo checkout; la carrera concurrente aún no se ha probado contra MySQL.
- El backend define gestión de imágenes como URL/metadata; no se encontró mecanismo de carga binaria/almacenamiento en API. No afirmar que las imágenes del prototipo estén instaladas en una ubicación accesible al móvil.

## Endpoints relevantes observados

Prefijo común `/api/v1`.

| Recurso | Métodos/rutas existentes observados |
|---|---|
| Productos | `GET/POST /products/`, `GET /products/{id}`, `PUT/DELETE /products/{id}`, `GET /products/featured`, `GET /products/new` |
| Categorías | `GET/POST /categories/`, `GET/PUT/DELETE /categories/{id}` |
| Imágenes | `GET/POST /products/{id}/images/`, `GET/PUT/DELETE /products/{id}/images/{image_id}` |
| Login/usuarios | `POST /auth/login`, `GET/POST /users/`, `GET/PUT /users/me`, `PUT /users/me/change-password`, `GET/PUT/DELETE /users/{id}` |
| Direcciones | `GET/POST /addresses/`, `GET/PUT/DELETE /addresses/{id}` |
| Favoritos | `GET/POST /favorites/`, `GET/DELETE /favorites/{product_id}` |
| Carritos | `POST /carts/`, `GET /carts/me`, `/history`, `/{id}`, `POST /carts/{id}/checkout`; líneas GET/POST/PUT/DELETE bajo `/carts/{id}/items` |
| Pedidos/pagos | pedidos GET/POST/GET por id/PUT/cancel; pagos GET/POST/PUT |
| Cupones | GET/POST/PUT/DELETE `/coupons/`, `POST /coupons/validate` |
| Inventario | `GET /admin/products/{id}/stock-movements`, `POST /admin/stock-movements` |
| Eventos/resultados | eventos GET/POST/PUT/cancel/inscripciones/resultados; administración de resultados bajo `/admin/events/...` |

La presencia de una ruta no demuestra que todos sus contratos usados por Android/Desktop coincidan ni que su operación se haya probado con MySQL.

## Pruebas ejecutadas en esta auditoría

| Prueba | Resultado | Alcance / límite |
|---|---|---|
| `API/.venv/Scripts/python.exe -m unittest discover -s tests -v` | PROBADO Y FUNCIONANDO: 13/13 | Usa SQLite en memoria. CRUD de routers y reglas; no MySQL real. |
| `API/.venv/Scripts/python.exe verify_mysql.py` | PROBADO Y FUNCIONANDO | Conecta a `holokai`, ve 17 tablas. No cambia esquema/datos. |
| GET `/api/v1/products/` | PROBADO Y FUNCIONANDO: HTTP 200, 20 filas | Lectura real a través de API/MySQL. |
| GET `/api/v1/categories/` | PROBADO Y FUNCIONANDO: HTTP 200, 5 filas | Lectura real a través de API/MySQL. |
| GET `/api/v1/events/` | PROBADO Y FUNCIONANDO: HTTP 200, 3 filas | Lectura real a través de API/MySQL. |
| `gradlew.bat assembleDebug` | PROBADO Y FUNCIONANDO | Gradle indicó BUILD SUCCESSFUL; todas las tareas up-to-date. APK debug 906385 bytes. |
| `dotnet build App/APP DESKTOP/Holokai.Admin.csproj -c Release -r win-x64 --no-restore` | PROBADO Y FUNCIONANDO | 0 errores, 0 advertencias. |
| Test de checkout repetido sobre carrito convertido | PROBADO Y FUNCIONANDO | Cubierto dentro de la suite SQLite; no prueba el bloqueo concurrente de InnoDB. |
| Emulador/UI, login y flujos manuales | PENDIENTE | Hay un emulador conectado; captura no mostró HOLOKAI y no se completó el flujo de UI. |
| CRUD MySQL desde Android/Desktop, compra y validación cruzada | PENDIENTE | No se alteró MySQL durante la auditoría. |

## Plan de implementación (dependencias)

1. **Contratos/endpoints y pruebas**: revisar las llamadas de Android y Desktop contra OpenAPI/rutas; resolver primero incompatibilidades y manejar estados/bloqueos/error. Conservar SQLite para tests automatizados y añadir cobertura separada para MySQL cuando pueda aislarse sin mutar datos existentes.
2. **Datos compartidos del catálogo**: Desktop listará/seleccionará datos reales; edición cargará registro y categoría; Android tendrá búsqueda/filtro, ficha, galería de URLs accesibles, favoritos y carrito con datos del producto. Verificar GET real antes de iniciar la UI.
3. **Cuenta y pedidos**: perfil/sesión persistente segura; direcciones reutilizables; vistas de pedido con snapshots históricos; checkout transaccional en backend. Revisar contratos y restricciones antes de cambiar API/esquema.
4. **Administración restante**: clientes, imágenes, inventario, pedidos, cupones, eventos/resultados; todas las listas deben cargarse y usar solo API. Añadir formularios pre-cargados y confirmación de acciones.
5. **Fidelidad visual**: migrar de widgets/placeholders actuales a layouts/componentes nativos reutilizables guiados por Figma; usar assets originales exportados a rutas locales, nunca URLs temporales. Trabajar frame por frame Android y Desktop.
6. **Pruebas integrales**: compilar, instalar, inspeccionar visualmente en emulador y abrir Windows; automatizar tests sin MySQL aparte de verificaciones de lectura. Para pruebas de escritura MySQL mantener datos y aplicar un procedimiento de limpieza aprobado/no destructivo; no ejecutar escrituras diagnósticas contra producción por defecto.
7. **Entrega**: regenerar artefactos solo tras los cambios de app, conservar el APK hasta que Android cambie; actualizar checklist con evidencia y dejar cada ítem no probado como PENDIENTE/BLOQUEADO.

## Riesgos y límites conocidos

- El estado de la base MySQL es real y fue comprobado para lectura; no se probó crear/editar/eliminar desde las interfaces.
- No se ha revisado campo por campo el DDL completo en esta fase. La base sigue sin cambios.
- Se detectaron nombres de endpoint y funcionalidades existentes, pero cada request Android debe contrastarse con el schema exacto antes de darla por terminada.
- La fidelidad visual no está aprobada: la UI Android actual no implementa los layouts del prototipo y Desktop no implementa la composición de los 13 frames.
- Los estados `PROBADO Y FUNCIONANDO` de arriba aplican exclusivamente a la prueba indicada; no generalizan el módulo completo.

## Actualización de implementación y verificación (13/12/2026)

### Cambios desde la auditoría inicial

- Android (`MainActivity.java`): se añadieron navegación Explorar/Buscar/Favoritos, filtro por categoría y texto, ficha de producto con lectura del endpoint de detalle, carga de imagen usando las URLs que expone la API, lectura/eliminación de favoritos, control de cantidad/líneas del carrito, checkout con direcciones guardadas y consulta de detalles de pedido. La dirección predeterminada se selecciona después de instalar el adaptador del Spinner.
- Desktop (`ManagementForm.cs`): se añadieron consultas/carga de valores para producto, categoría, imágenes, pedidos, movimientos, eventos, cupones y permisos de usuario antes de editar. Sigue siendo necesario comprobarlos desde la interfaz con una sesión real.
- API (`routers/carts.py`): checkout bloquea la fila del carrito mientras comprueba el estado para serializar intentos concurrentes. No se alteró el esquema. La concurrencia real no se probó contra MySQL.

### Resultados recientes

| Verificación | Resultado | Límite |
|---|---|---|
| `python -m unittest discover -s tests -v` con el venv de API | 13/13 pasan | SQLite en memoria; no prueba escrituras MySQL. |
| `verify_mysql.py` | Conexión correcta y 17 tablas | Solo lectura. |
| GET products/categories/events en `127.0.0.1:8000` | HTTP 200; 20/5/3 filas | Lecturas servidas por la instancia local conectada a MySQL. |
| `gradlew.bat assembleDebug` | BUILD SUCCESSFUL después de los cambios Android | Aviso de funciones Gradle obsoletas, sin error de compilación. |
| Instalación Android | El APK anterior se instaló en el emulador; se generó una APK nueva | La nueva APK no quedó verificada visualmente. La captura de automatización mostró una ventana ajena a la app. |
| `dotnet build ... -c Release -r win-x64` | 0 errores, 0 advertencias | No equivale a abrir y recorrer WinForms. |
| `dotnet publish ... --self-contained true` | Publicación creada en `ENTREGA/DESKTOP` | El inicio y la pantalla de login se comprobaron en la revalidación registrada al final. |
| CRUD mutante en MySQL desde cliente | PENDIENTE | No se crearon ni alteraron datos de diagnóstico. |

El APK de entrega se actualizó en esta revalidación con el build instalado y probado en el emulador (907149 bytes). La publicación Windows autocontenida también se regeneró desde el código actual y se probó hasta su pantalla de login. La documentación de entrega no contiene `.env` ni credenciales.

La cobertura visual de Figma se limita a las pantallas representativas señaladas en la auditoría. Los flujos implementados siguen teniendo diseño simplificado y no se consideran equivalentes a todas las pantallas del prototipo hasta completar revisión visual/manual.

## Revalidación del repositorio (13/12/2026)

Se revisó la rama `develop` en `e34a1a0`; GitHub contiene el mismo commit. El árbol estaba limpio al iniciar la revisión. También existe la rama `codex/holokai-sdd-complete`, pero su diferencia es extensa e incluye eliminar el runner y los tests MySQL protegidos; no se incorporó.

| Comprobación de esta sesión | Resultado | Alcance |
|---|---|---|
| `python -m unittest discover -s tests -v` con `API/.venv` | 13/13 OK | La configuración de cada test crea SQLite en memoria. No toca MySQL. |
| `python mysql_integration.py` | Se detuvo antes de conectar | No existe `API/.env.mysql-test`; el runner mostró el bloqueo previsto. No se leyó ni imprimió `API/.env`. |
| GET local `/health`, `/api/v1/products/`, `/api/v1/categories/`, `/api/v1/events/` | HTTP 200 en las cuatro rutas | Comprobaciones de solo lectura por la API local; no acreditan operaciones de escritura. |
| Android `assembleDebug` | BUILD SUCCESSFUL | Compilado con outputs en carpeta temporal. Gradle mostró avisos de funciones obsoletas, sin errores. |
| Android en emulador | Catálogo, búsqueda “Pikachu”, detalle y Explorar/categoría mostraron contenido | Prueba manual de lectura con el APK recién compilado; no se tocaron favoritos, carrito ni checkout. |
| Desktop WinForms | Ventana de login abre y se muestra correctamente | No se usaron credenciales; no se verificaron formularios administrativos ni operaciones autenticadas. |
| Desktop `dotnet build` Release, win-x64 | Correcto: 0 errores, 0 advertencias | DLL de salida temporal. Se restauraron los intermediarios versionados modificados por el build. |
| Desktop `dotnet publish` self-contained | Publicación correcta y actualizada en `ENTREGA/DESKTOP` | El ejecutable publicado abre el login; no se inició sesión. |
| Flujos completos de Android/Desktop y escrituras MySQL | Pendiente | Solo se completaron las navegaciones de lectura indicadas arriba. No se usaron credenciales. `holokai` no se usó para escritura. |
| Inspección nueva de Figma | Bloqueada | La herramienta informó límite de llamadas Starter; la comparación visual no se repitió. |

La inspección de fuentes confirma código de navegación y llamadas HTTP en Android, así como formularios administrativos y llamadas API en Desktop. Esto no demuestra que los flujos funcionen desde la UI con una API/MySQL reales ni que coincidan completamente con los frames de Figma. El estado de la checklist SDD se actualizó por separado para reflejar esa diferencia.

## Fase 2 visual — revalidación

| Área | Comprobado en esta sesión | Pendiente visual/funcional |
|---|---|---|
| Android | Inicio, Explorar, Buscar y detalle abiertos en emulador; capturas comparadas con las referencias 135253 y 135304. Datos de catálogo proceden de GET reales. | Favoritos, carrito, checkout, pedidos, perfil y pantallas secundarias no se recorrieron visualmente en esta fase. Inicio/catálogo/detalle siguen mostrando diferencias de composición frente a Figma. |
| Desktop | Login del build local abierto y captura comparada con 135344. `dotnet build --no-restore`: 0 errores, 0 advertencias. | No se inició sesión; dashboard, tablas, ventanas secundarias y operaciones no se verificaron desde la UI. La captura de login sigue siendo más amplia que Figma. |
| Android build | `gradlew.bat assembleDebug`: BUILD SUCCESSFUL después de los últimos cambios. | Aviso de API/deprecaciones Gradle, sin fallo de compilación. |
| API | `python -m unittest discover -s tests -v`: 13/13 OK sobre SQLite en memoria. | Sin pruebas de escritura MySQL; `holokai` permanece intacta. |

Cambios visuales de esta fase: orden del destacado antes de categorías en Inicio, campana/carrito en la cabecera Android y marcador neutro para productos sin imagen; tablas de Desktop convierten explícitamente sus campos API a columnas. Las capturas ejecutadas se guardaron fuera del repositorio. La adaptación completa pantalla por pantalla y las pruebas autenticadas siguen pendientes.

## Fase final de contenido y entrega — 13/12/2026

| Área | Comprobación ejecutada | Resultado actual |
|---|---|---|
| API / seed | `API/.venv/Scripts/python.exe -m unittest discover -s tests -v` | 17/17 correctas con SQLite en memoria. Seed idempotente probado con y sin administrador; se validan catálogo, pedidos, pagos, resultados y relaciones. Los registros se descartan con la base temporal. |
| Protección MySQL | `seed_demo_data.py` sin configuración segura y `verify_mysql.py` | Sin `APP_ENV=test`, ambos se detuvieron antes de conectar. El archivo local apunta a `holokai_test`/`holokai_test_api`; tras completar `APP_ENV=test`, una consulta de lectura recibió `Access denied`. No se hicieron escrituras ni se tocó `holokai`. |
| DDL MySQL | Validación estática del SQL | 17 tablas; todas las referencias apuntan a tablas presentes; las definiciones de tabla coinciden con el snapshot anterior. `USE holokai_test` y restauración de `FOREIGN_KEY_CHECKS` presentes. No se ejecutó SQL. |
| Android | `gradlew.bat assembleDebug` | BUILD SUCCESSFUL. APK copiado a `ENTREGA/ANDROID/HOLOKAI.apk`; SHA-256 coincide con el APK recién compilado. ADB no está disponible, así que no se instaló ni capturó en dispositivo. El build informa APIs deprecadas y avisos Gradle, sin fallo. |
| Desktop | `dotnet publish ... -c Release -r win-x64 --self-contained true` | Publicación correcta en `ENTREGA/DESKTOP/Final` (243 archivos). El EXE nuevo inició durante la comprobación. La carpeta raíz no se pudo reemplazar porque una instancia previa seguía abierta; se conservó esa instancia y se generó una publicación independiente. |
| Flujos integrales | Interfaz + API + MySQL | Pendientes: no se pudo autenticar contra una instancia de prueba con permisos, y no se recorrieron todos los flujos manuales. |

El seed define **29 productos, 5 eventos, 6 resultados, 8 clientes ficticios y 12 pedidos** con sus líneas y pagos. Esos conteos se comprobaron en SQLite temporal; MySQL no recibió ese contenido. El acceso a `holokai_test` debe ser habilitado por quien administre MySQL antes de ejecutar el seed o las pruebas de escritura.

## Diagnóstico de autenticación MySQL — 13/12/2026

- Configuración local comprobada sin imprimir secretos: `APP_ENV=test`, `DB_NAME=holokai_test`, `DB_USER=holokai_test_api`, `DB_HOST=127.0.0.1`, puerto `3306`; la dirección resuelve a `127.0.0.1`.
- La conexión de solo lectura y `seed_demo_data.py` reciben error MySQL `1045` (`Access denied for user 'holokai_test_api'@'localhost'`). La autenticación falla antes de `CURRENT_USER()`/`SHOW GRANTS`; con esta cuenta no se pueden distinguir contraseña, cuenta host o privilegios. El seed se aborta en su preflight sin escribir.
- No se ejecutó SQL de administración, no se cambió ninguna cuenta o permiso y no se accedió a `holokai`. La guía `API/tests/mysql/README.md` contiene instrucciones para que el administrador cree/repare las cuentas locales y les conceda privilegios únicamente sobre `holokai_test`.
- La integración real sigue **BLOQUEADA** hasta que el administrador aplique esos pasos y confirme acceso. Después aún hay que validar el esquema, bootstrap de ADMIN de pruebas, seed, conteos y CRUD por API en MySQL.
