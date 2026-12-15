# V12.7 — Firmas, acto resolutivo, certificados privados y descargas

Base: RSU_UNAB_WEB_STITCH_V12_6. Copiar los archivos del parche sobre la raíz del repositorio (la carpeta que contiene `app`, `web` y `requirements.txt`). No borrar `.git`, `.env` ni las variables de Render. Realizar copia de seguridad de código y TiDB antes de desplegar.

## Cambios

- Proyectos RSU: los selectores de firma de los informes y del equipo recuperan automáticamente la imagen guardada, cuando el usuario tiene permiso para consultarla. Se mantiene la confirmación de autorización. Se agregó el botón «Actualizar firma» dentro de los formularios, y una opción independiente en Perfil para registrar la firma preferida del titular. Las firmas se optimizan con las reglas de V12.4. El titular puede autorizar que los anteriores registradores de su firma utilicen también la actualización de perfil. No se permite a un usuario sin relación previa consultar indiscriminadamente las firmas ajenas. Las firmas de documentos históricos no se sobrescriben.
- La nueva tabla `rsu_person_signature` conserva una referencia a una imagen privada (R2 si está configurado). Se crea automáticamente mediante `ensure_project_lifecycle_schema()` en el arranque. Mantener `SCHEMA_INIT_ON_START=true` y permiso de creación de tablas. No se requiere un script manual. Las imágenes reemplazadas no se eliminan automáticamente de R2; no se realiza migración masiva ni limpieza de objetos históricos.
- Etapa 3: emitir el memorándum ya no marca el acto resolutivo como registrado. El administrador o director RSU registra el número, fecha, autoridad y archivo del acto. Solo después se habilita el inicio de ejecución por el responsable. Se permite registrar el acto en expedientes antiguos aún a la espera de ejecución, si tienen memorándum. No se retroceden expedientes que ya se están ejecutando o cerraron.
- Certificados: la lista de anexos, los endpoints individuales y los archivos ZIP de proyectos y actividades se restringen a los certificados del usuario autenticado, incluso para administradores. Los administradores conservan la emisión por lote; los indicadores institucionales no se modifican. Los certificados se emiten únicamente con la firma institucional válida del director(a) RSU activo. Se consulta el estado de la firma al abrir el formulario; la imagen se recupera directamente en el servidor desde Roles y autoridades/R2. No se usa la firma personal del administrador ni se permite reemplazar la firma institucional desde la emisión. Si no está disponible, actualizarla desde Roles y autoridades.
- Se agregó un diálogo independiente para cargar los detalles en las tres modalidades y para descargas. El navegador recibe el nombre del archivo que informa el servidor (Content-Disposition); no se garantiza que el usuario complete el guardado local. Los nombres incluyen título, facultad del responsable y período académico, seguidos del tipo de documento para distinguir anexos, memorándums y certificados. Ejemplo: `Educacion_digital-Facultad_de_Ingenieria-2026-II-anexo-2.pdf`. Se conservan extensiones; se normalizan espacios, acentos y caracteres incompatibles con Windows. Se usan marcadores explícitos cuando falta facultad o período. Reportes globales y firmas sin proyecto no usan este patrón. Los legajos ZIP se generan de manera individual para no compartir certificados entre solicitudes, y se eliminan de la caché local tras el envío; no se suben a R2 porque se pueden regenerar.

## Publicar

```powershell
git status
git add app web tests/test_v127.py tests/test_download_v127.js V12_7_ACTUALIZACION.md
git --no-pager diff --cached --stat
git commit -m "V12.7 - Firmas acto resolutivo certificados y descargas"
git push origin main
```

En Render comprobar despliegue exitoso, `SCHEMA_INIT_ON_START=true` y `/api/v1/live`. Mantener las variables TiDB/R2 existentes. Abrir la página y hacer Ctrl+F5.

## Pruebas de aceptación en Render (pendientes)

1. Ingresar como responsable, seleccionar un integrante con firma previamente autorizada, comprobar vista previa y confirmación; actualizar desde el formulario.
2. Desde una segunda cuenta, actualizar firma propia en Perfil; comprobar que los documentos emitidos antes conservan su firma histórica.
3. Aprobar un proyecto, verificar que Autorización/Acto Resolutivo está pendiente, registrar PDF y luego iniciar ejecución como responsable.
4. Con dos cuentas participantes, comprobar que cada una ve y descarga solo su certificado, incluso en el ZIP; probar acceso directo con ID ajeno (403).
5. Emitir certificados con firma institucional registrada, comprobar que la imagen y el nombre de la Dirección aparecen en el PDF; verificar mensaje si la firma no existe.
6. Abrir detalles de las tres modalidades, descargar anexos, certificados y memorándums; verificar ventana de carga, nombre y extensión, así como error de archivo inexistente.

Pruebas locales aisladas: 46 pruebas Python y 5 subpruebas, 10 comprobaciones JS nuevas y 9 comprobaciones JS de V12.6, compilación Python y sintaxis JS. No se ha probado el servicio real, la nueva tabla en TiDB, la autenticación completa ni el flujo integral de emisión con los datos publicados.
