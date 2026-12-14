# Publicar RSU UNAB V12 — piloto en Render + MySQL remoto

El enlace permitirá abrir el login en Internet, pero no sustituye el usuario y contraseña. Mantén la base local intacta. Antes de utilizar personas, firmas o expedientes reales, obtén autorización institucional y prueba con datos ficticios. Los roles y flujos aún requieren auditoría de autorización de extremo a extremo.

## 1. Preparar la base y los archivos

- Detén FastAPI local durante la exportación. En Workbench, Server > Data Export, selecciona `rsu_unab`, todas las tablas/vistas, Dump Structure and Data, Export to Self-Contained File. Guarda el respaldo fuera del repositorio. Si la exportación muestra Advanced Options, usa `set-gtid-purged=OFF` y `no-tablespaces` cuando estén disponibles. No uses el respaldo anterior a la limpieza para restaurar el estado actual.
- Conserva copia de las carpetas `uploads`, `private_storage`, `private_rsu_workflow`, `generated_pdfs_private` si existen. No subas estas carpetas a GitHub. Un respaldo SQL no incluye las imágenes/PDF físicos.
- Para el piloto público usa una base separada con identidades de prueba y credenciales únicas, no datos personales reales. Conserva los catálogos, roles y una cuenta administrativa de prueba válida (bcrypt) preparada en el sistema local. Si utilizas una copia autorizada de la base actual más adelante, verifica rutas antiguas y vuelve a adjuntar firmas de autoridades desde el módulo correspondiente o migra los archivos y referencias de forma controlada.

## 2. GitHub (repositorio privado)

Crea un repositorio privado vacío, por ejemplo `rsu-unab-web`. No inicialices con README si vas a seguir los comandos siguientes. Instala Git y, en PowerShell, ubícate dentro de la carpeta RSU_WEB (donde están Dockerfile, app, web y requirements.txt):

```powershell
git init
git add .
git status --short
git commit -m "RSU V12 sin demostracion"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/rsu-unab-web.git
git push -u origin main
```

Revisa antes del commit que no aparezcan `.env`, copias SQL, firmas, credenciales ni archivos privados. Si ya tienes un repositorio, puedes utilizarlo tras revisar también su historial; si contiene secretos, rótalos y utiliza un repositorio limpio. GitHub puede solicitar autenticación de navegador. No uses tu contraseña de GitHub como contraseña de MySQL.

## 3. MySQL remoto (ejemplo Aiven)

En https://console.aiven.io/ crea un servicio MySQL de capacidad adecuada (verifica coste, región y autorización). En su sección Databases crea `rsu_unab`. Copia los valores Host, Port, User, Password de conexión y descarga el certificado CA. Crea un usuario dedicado para la aplicación (no root); para iniciar esta versión necesita permisos de lectura/escritura y de creación/alteración de sus tablas e índices dentro del esquema, por las migraciones heredadas. Usa permisos mínimos comprobados. Si el proveedor restringe el DDL, realiza las migraciones con una cuenta autorizada y prueba el arranque.

En Workbench, crea una nueva conexión con esos datos, en SSL usa Require and Verify Identity y CA del proveedor; prueba la conexión. Importa tu copia de prueba mediante Server > Data Import > Import from Self-Contained File, esquema `rsu_unab`. Revisa previamente las vistas del dump: si incluyen ``DEFINER=`root`@`localhost``` no podrás asumir esa identidad remota; recrea las vistas con el usuario autorizado e `SQL SECURITY INVOKER`, retirando el DEFINER anterior de las definiciones (puede estar en comentarios versionados de MySQL). Si falla por privilegios, GTID o tablespaces, resuelve la exportación/importación; no desactives integridad ni seguridad para ignorarlo. No borres el original.

Comprueba tablas, las dos vistas `vw_horas_voluntariado`, `vw_historial_certificados`, catálogo de roles, cuenta administrativa de prueba y ausencia de datos no autorizados. MySQL remoto no usa el host 127.0.0.1 de tu PC. Restringe red a los IP de tu PC para importar y los rangos de salida de Render para operar, cuando el proveedor lo permita. Mantén TLS verificado.

## 4. Render

En https://dashboard.render.com/ usa New > Web Service > Git Provider, conecta GitHub y selecciona tu repositorio privado y rama main. Root Directory vacío si el Dockerfile está en raíz; Runtime Docker; Dockerfile Path `./Dockerfile`; sin sobreescribir el comando Docker. Nombre de ejemplo `rsu-unab-web` (puede estar ocupado). Elige región y plan. Para LibreOffice se recomienda iniciar las pruebas con 1 CPU/2 GB, ajustar a carga real; el plan gratis es efímero y no conserva firmas ni documentos. Consulta https://render.com/pricing antes de aceptar un pago.

En Advanced/Disks, agrega un disco persistente en `/var/data` (por ejemplo 5 GB iniciales, según volumen). No montes sobre `/app`. Un solo servicio/worker usa ese disco; no escalar horizontalmente sin adaptar almacenamiento y tareas.

En Environment configura las variables de `.env.render.example` con tus valores, no publiques el archivo real. Genera SECRET_KEY localmente con `python -c "import secrets; print(secrets.token_urlsafe(48))"`. En Secret Files agrega `mysql-ca.pem` con el contenido del certificado CA descargado de Aiven. En `DB_SSL_CA` usa `/etc/secrets/mysql-ca.pem`. `CORS_ORIGINS` debe ser la URL HTTPS exacta asignada al servicio. En Health Check Path usa `/api/v1/health`. El puerto lo proporciona Render.

El Dockerfile tiene todas las dependencias de sistema necesarias previstas para LibreOffice, aunque la construcción y la conversión real quedan por probar. Despliega, revisa Logs y, cuando el servicio esté Live, abre la URL onrender.com. No habilites el uso real si aparecen errores de arranque. La cuenta del proveedor y las credenciales son administradas por ti, no están en este ZIP.

## 5. Pruebas y autorización

Comprueba en dos cuentas de prueba: login, permisos, búsqueda, creación de convocatoria y proyecto, evaluación y observación, anexos PDF, firma, perfil, certificados y descargas. Comprueba que un estudiante no puede consultar ni modificar expedientes de otros llamando directamente a la API. Verifica que el almacenamiento persiste tras reinicio y redeploy y que se puede restaurar base + archivos. Ajusta reglas normativas, privacidad, límites, tiempos de respuesta y retención. Los generadores heredados pueden requerir correcciones en Linux y los archivos con rutas Windows deben restaurarse y remapearse. Si hay datos reales, coordina protección de datos, políticas de acceso, auditoría y autorización institucional antes de abrir el servicio.

Documentación: https://render.com/docs/web-services ; https://render.com/docs/disks ; https://render.com/docs/configure-environment-variables ; https://aiven.io/docs/products/mysql/howto/connect-from-mysql-workbench
