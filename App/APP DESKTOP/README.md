# HOLOKAI Desktop

Panel administrativo de Windows Forms en C# que consume FastAPI. Conserva el enfoque visual oscuro descrito en `SDD/markdowns/desktop.md`.

## Ejecución

Requiere Windows y .NET 8 SDK. Arranca la API con MySQL configurado y ejecuta:

```powershell
dotnet run --project "App/APP DESKTOP/Holokai.Admin.csproj"
```

Indica la URL del backend y entra con una cuenta `ADMIN`. El bootstrap local disponible en `API/bootstrap_admin.py` está protegido para `holokai_test` y requiere credenciales de ese entorno; no se debe utilizar para crear cuentas en la base principal. La API comprueba permisos en todas las rutas; el panel también verifica el rol tras iniciar sesión.

El panel permite consultar usuarios, productos, categorías, pedidos, eventos y cupones. Gestión por módulos ofrece formularios específicos para alta, edición y desactivación de productos/categorías, gestión de imágenes, cambios de estado de pedidos, movimientos de inventario, eventos/inscripciones/resultados, cupones y cuentas. Ambas aplicaciones consumen la misma URL de API y, por tanto, consultan el mismo MySQL.
