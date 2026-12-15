# V12.14 — Reportes e integrantes en la búsqueda

Base: V12.13. Cambios sin migraciones ni variables de entorno nuevas.

## Reportes
- Seleccionar Todos significa consultar todos los períodos, no solo el activo. El servidor rechaza identificadores de período o facultad desconocidos, en lugar de aplicar otro filtro silenciosamente.
- La tabla web, la impresión y la exportación Excel usan el mismo origen (`_export_rows`) y criterios de período y facultad. Se conservan los expedientes anuales que se superponen al ciclo seleccionado.
- Las consultas de reportes excluyen proyectos eliminados lógicamente; se amplía el cálculo de facultad del responsable a afiliaciones, autoridades y administrativos. Director de Facultad conserva su alcance y no puede ampliarlo mediante parámetros.
- La consulta principal del reporte no agrupa filas ni concatena equipos en SQL; los nombres se recuperan en lotes sin el límite de GROUP_CONCAT. Se incluyen responsables, corresponsables, asesores, colaboradores y voluntarios activos. Los contadores de colaboradores conservan la definición previa de integrantes distintos del responsable.
- La tabla web muestra los campos del reporte, incluidos los participantes, período, facultad, modalidad, estado, línea, aprobación, colaboradores, beneficiarios y observaciones. Los filtros se aplican en el servidor; se muestra un mensaje si falla la consulta o si no hay datos, y se deshabilitan impresión/exportación mientras no haya resultados vigentes. El botón Imprimir reporte usa la tabla cargada; el Excel vuelve a consultar los mismos filtros (puede variar si se modificaron datos en paralelo).
- La impresión web oculta navegación y controles, ajusta la tabla a A4 horizontal; el Excel establece área de impresión y repetición de encabezados. Las limitaciones de Excel por celda y altura de fila se mantienen; para equipos extremadamente grandes se recomienda consultar la tabla web.

## Búsqueda
- Los endpoints de listado de las tres modalidades devuelven `equipo_busqueda` únicamente a los roles administrador_rsu y director_rsu, y solo de los expedientes ya autorizados. No se envían DNI, firmas ni otros datos personales adicionales.
- La búsqueda admite nombre/apellidos de responsables, corresponsables, asesores, colaboradores y voluntarios, coincidencias parciales y sin tildes, incluso en orden inverso. Se combinan con los filtros existentes. No se modifican permisos, inscripciones ni el alcance de los demás perfiles.

## Publicación
1. Extraer el parche sobre el repositorio que contiene V12.13 (no eliminar `.env` ni `.git`).
2. `git status`
3. `git add app web tests/test_reports_v1214.py tests/check_ui_v1214.py V12_14_ACTUALIZACION.md`
4. `git --no-pager diff --cached --stat`
5. `git commit -m "V12.14 - Reportes y busqueda por integrantes"`
6. `git push origin main`
7. Confirmar despliegue en Render y actualizar el navegador (Ctrl+F5).

## Pruebas
- `PYTHONPATH=. python tests/test_reports_v1214.py`: 6 pruebas sobre SQLite en memoria adaptando marcadores y funciones de fecha/concatenación, con datos ficticios. Excel abierto y área de impresión verificada con openpyxl. Consultas de indicadores avanzados simuladas en la prueba del contrato del dashboard.
- `python tests/check_ui_v1214.py`: Chromium con API simulada, incluyendo filtros, exportación, PDF de impresión, errores/reintento y búsqueda en los seis pares rol/modalidad.
- `python -m compileall -q app` y `node --check web/assets/app.js`.
- Pendiente: comprobar las consultas MySQL/TiDB, descarga e impresión con los datos reales del servicio, y los logs de Render si persiste un error. No se modificó la BD ni se accedió al entorno desplegado.
