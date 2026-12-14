# RSU UNAB V12.2 — R2 y estabilidad

Base: ZIP V12 de publicación más parche V12.1 (GROUP BY de voluntariado). No hay nueva migración SQL ni cambio en diseño Stitch.

## Antes de actualizar

- Revocar el token R2 que se mostró en una captura. Crear uno nuevo con Object Read & Write solo para `rsu-unab-documentos`. Mantener el bucket privado (sin r2.dev ni dominio público).
- No compartir claves en el chat ni subirlas a GitHub. Usar las credenciales S3 Access Key ID y Secret Access Key, no Token Value.
- Guardar un respaldo SQL actual y los archivos privados que aún existan. El disco de Render Free es efímero. R2 no recupera archivos que ya desaparecieron ni convierte rutas antiguas de Windows automáticamente. Volver a adjuntar las firmas/evidencias de prueba que ya no existan; no borrar todos los archivos privados.
- Hacer una copia de la carpeta del repositorio local, conservando `.git` y `.env`.

## Actualización del repositorio existente

Descomprimir el ZIP de parche en la raíz del repositorio (donde está Dockerfile y app/). Aceptar reemplazos. No copiar archivos secretos ni el ZIP al repositorio. El ZIP completo es una alternativa; no reemplazar `.git` ni `.env`.

En Render > Environment > Edit, agregar las variables siguientes. No eliminar las existentes (incluidos DB_SSL_VERIFY, DB_SSL_CA, DB_PASSWORD y SECRET_KEY). Mantener UPLOAD_DIR=/var/data/uploads y PRIVATE_STORAGE_DIR=/var/data/private_storage.

```
STORAGE_BACKEND=r2
R2_BUCKET_NAME=rsu-unab-documentos
R2_ACCOUNT_ID=TU_ACCOUNT_ID
R2_ACCESS_KEY_ID=TU_NUEVO_ACCESS_KEY_ID
R2_SECRET_ACCESS_KEY=TU_NUEVO_SECRET_ACCESS_KEY
R2_ENDPOINT_URL=https://TU_ACCOUNT_ID.r2.cloudflarestorage.com
DB_POOL_SIZE=6
DB_POOL_WAIT_SECONDS=15
SCHEMA_INIT_ON_START=true
NOTIFICATION_INITIAL_DELAY_SECONDS=45
```

`R2_ACCOUNT_ID` es informativo; se usa el endpoint completo. No agregar el Token Value. Si no existe un archivo CA nuevo, mantener el que ya funcionaba para TiDB. No usar comillas adicionales. R2 se cobra por excedentes aunque el costo base sea cero.

`SCHEMA_INIT_ON_START=true` conserva la inicialización de la versión anterior. En la instancia ya inicializada y verificada con V12.1 se puede usar `false` para no ejecutar DDL y semillas en cada reinicio; no usar `false` si la importación o el esquema está incompleto. Volver a `true` ante migraciones que lo requieran. Las convocatorias anuales también se verifican en los flujos de creación existentes.

Elegir Save only en Render (si está disponible) antes del push. Así no se reinicia la versión antigua con variables que todavía no reconoce. Después, en PowerShell dentro del repositorio:

```
git status --short
git diff --stat
git add app web/assets/app.js requirements.txt .env.example .env.render.example .gitignore .dockerignore tests V12_2_ACTUALIZACION.md
git diff --cached --stat
git commit -m "V12.2 - R2 privado y estabilidad de FastAPI"
git push origin main
```

Si no hay auto-deploy, seleccionar Manual Deploy > Deploy latest commit. Verificar el nuevo commit y Deploy succeeded. No cambiar de plan. Mientras la primera V12.2 inicia, conservar el health check `/` que ya existe; después de verificar la ruta nueva `/api/v1/live` devuelve 200, ir a Settings > Health Checks y configurar `/api/v1/live`. Si guardar provoca un despliegue, verificar que termina. No cambiar a la nueva ruta antes de desplegar el código que la implementa.

## Verificar el despliegue

1. https://rsu-unab-web.onrender.com/api/v1/live => {"status":"ok"}; solo indica que FastAPI responde.
2. https://rsu-unab-web.onrender.com/api/v1/health => database=true, comprueba TiDB.
3. Iniciar sesión y verificar Inicio, Proyectos, Actividades, Voluntariado, Roles y Autoridades. Si un origen falla, Inicio muestra datos parciales y el módulo fallido no se cuenta como cero.
4. Adjuntar una firma ficticia nueva a una autoridad (y una firma de integrante en un proyecto de prueba). Comprobar en R2 Objects la aparición de archivos en `rsu/uploads/authority_signatures/` y `rsu/private_rsu_workflow/` respectivamente.
5. Generar un PDF y verificar que aparezca en R2. El contenido generado usa las plantillas existentes; no se modificaron sus diseños. Revisar visualmente firma y documento.
6. Hacer una prueba controlada después de respaldar archivos antiguos: Manual Deploy > Restart service (o un nuevo despliegue). Comprobar la misma firma y descarga del documento sin volver a adjuntarlos. Si la copia local sobreviviera, probar después de una nueva instancia o suspensión; no borrar archivos a mano en producción.
7. En Render > Events y Logs verificar si se repiten los timeouts. El pool y el desplazamiento de I/O bloqueante fuera del loop ASGI reducen el riesgo, pero no garantizan tiempos ni eliminan los límites Free.

## Diseño de la integración

- Los archivos nuevos se cargan a R2 antes de registrar su referencia correspondiente. El acceso sigue pasando por endpoints autenticados; R2 no se vuelve público. Cuando falta la copia local, se recupera por clave derivada de la ruta privada y se escribe en caché mediante un temporal. Se rechazan rutas fuera de las raíces administradas. El servidor no depende de un disco persistente para recuperar archivos que ya están en R2.
- Prefijos: `rsu/uploads/`, `rsu/private_storage/`, `rsu/private_rsu_workflow/`, `rsu/generated_pdfs_private/`. Las rutas de la base de datos se conservan para evitar migraciones; no modificar los dos directorios de Render sin plan de migración. PDF de proyectos con huella de contenido y su sidecar se conservan en R2. Algunos documentos de otros procesos se regeneran o sobrescriben según la lógica anterior; no es un archivo histórico inmutable.
- Pool de conexiones limitado a 6 por proceso, creado de manera diferida. Reutiliza conexiones y verifica su vigencia; rollback antes de reutilizar; descarta conexiones fallidas. No se deshabilita ONLY_FULL_GROUP_BY ni TLS.
- Los handlers async que hacen I/O sincrónico en los módulos activos y la tarea de recordatorios se desplazan a un máximo de dos trabajadores. Las notificaciones WebSocket se envían en el loop ASGI original. LibreOffice se serializa por proceso. La generación no usa una cola de trabajos externa; sigue ligada a la solicitud.
- `/api/v1/live` no toca DB ni R2; `/api/v1/health` permanece como comprobación de DB. La auditoría de hashes sigue al arrancar. La tarea de recordatorios tiene un retraso configurable inicial (45 s).
- No se añaden Redis, paginación del lado del servidor, caché de catálogos ni índices SQL. Se deben medir los tiempos reales antes de aplicar otras optimizaciones. El sistema sigue siendo piloto, una instancia y un worker Uvicorn.

## Pruebas y limitaciones

Validado: compilación de Python, sintaxis JS, 9 pruebas aisladas con almacenamiento S3 y conexión MySQL simulados; generación real de un PDF de voluntariado con firma restaurada en la simulación; prueba de FastAPI con las dependencias MySQL y bcrypt sustituidas por stubs (liveness, página principal, OpenAPI y autenticación requerida). La prueba de autenticación solo verifica el rechazo de acceso sin token. No se realizó despliegue real, no se conectó a TiDB/R2 reales ni se construyó Docker aquí; faltan MySQL Connector y bcrypt en el entorno de verificación. Ambos están en requirements.txt. No se ha probado cada anexo y flujo contra la nube. 

Si hay un fallo de base de datos después de subir un archivo, puede quedar un objeto huérfano en R2; no borrar automáticamente objetos con referencias inciertas. Si un documento antiguo no se encuentra, restaurarlo desde respaldo o volver a adjuntarlo por el flujo autorizado. Los archivos que ya se perdieron en Render no son recuperables por esta actualización.

Documentación: https://developers.cloudflare.com/r2/examples/aws/boto3/ y https://render.com/docs/configure-environment-variables.
