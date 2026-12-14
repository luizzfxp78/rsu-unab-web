# V12 — Base de publicación, derivada de V11

- Pantalla de acceso: se eliminaron los tres botones de demostración y su texto. Se retiró el evento que creaba la sesión ficticia, la semilla de datos de demostración y DEMO_WINDOWS.bat. La variable demo es constante falsa; se conservaron ramas internas inalcanzables para reducir cambios no relacionados en el frontend. No se ofrece una sesión ficticia.
- Se agregó Dockerfile para Python 3.12 y LibreOffice en Linux, puerto dinámico PORT y un worker.
- Se agregaron .gitignore, .dockerignore, plantilla de variables remotas y guía de publicación.
- En APP_ENV=production se exige clave larga, contraseña MySQL, usuario no root, CA y verificación TLS, rutas absolutas y CORS no comodín. Se mantienen los contratos de la API y /openapi.json utilizado por formularios, sin Swagger/Redoc interactivos en ese entorno.
- Se incorporaron cabeceras de seguridad básicas, límite de intentos de login por dirección IP (en memoria, un worker) y mensajes de credenciales genéricos. El límite no sustituye protección distribuida ni una auditoría; verificar comportamiento detrás del proxy y en redes compartidas.
- No se alteró el esquema SQL por esta actualización. El servidor mantiene sus migraciones previas de arranque.

## Verificación V12
- Sintaxis de todos los scripts JS (node --check) y compilación de Python (compileall): correctas.
- Prueba aislada de generación de la pantalla de login en Node con DOM mínimo: existe botón de ingreso, no aparecen los tres accesos de demostración, no existe su manejador y la sesión inicia sin usuario/token.
- Prueba de configuración con archivos temporales: se rechaza ausencia de CA y clave corta y se crean los directorios configurados. No es una prueba de conexión TLS real.
- No se pudo ejecutar FastAPI completo aquí (faltan mysql-connector-python y bcrypt), ni construir Docker (sin docker instalado), ni verificar MySQL remoto, navegador completo, PDF, permisos o despliegue. Verificar con datos ficticios y autorización antes de usar datos reales.
