# RSU UNAB · Intranet web / primera versión de integración

Interfaz web basada en las referencias Stitch adjuntas, con navegación y formularios conectados a los contratos del servidor FastAPI V93 proporcionado. HTML, CSS y JavaScript sin compilación. Conserva la base relacional MySQL `rsu_unab`. No se incluyen credenciales, respaldo de registros personales ni archivos privados de expedientes. No está desplegada en Internet.

## A. Probar el diseño sin base de datos

1. Extrae el ZIP. Abre `DEMO_WINDOWS.bat` (Python instalado). Alternativamente, desde la carpeta `web`, ejecuta `python -m http.server 8080 --bind 127.0.0.1` y entra a http://127.0.0.1:8080.
2. Pulsa **Explorar demostración**. La demo utiliza datos ficticios en memoria, admite navegación, filtros, registro simulado de convocatorias/expedientes y avance simulado de etapas. Los cambios desaparecen al recargar. No genera documentos oficiales ni escribe en MySQL. Algunos formularios de administración solo están disponibles en el modo conectado.

## B. Conectar con MySQL (entorno local de pruebas)

1. Conserva una copia de seguridad de tu base original. Restaura el respaldo `baseRSU.sql.zip` que ya tienes en una base de pruebas (preferiblemente MySQL 8). Revisa los DEFINER de ambas vistas y las rutas de archivos; no uses registros privados reales para pruebas. No se incluye un importador automático que borre o cambie tu base.
2. Instala Python 3.12 o 3.13 recomendado y MySQL. Desde PowerShell en la carpeta `RSU_WEB`:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

3. Edita `.env`. Configura DB_HOST, DB_PORT, DB_USER, DB_PASSWORD y DB_NAME para la base de prueba. Sustituye SECRET_KEY por el valor aleatorio del comando. No compartas `.env`. Usa una cuenta existente habilitada con hash bcrypt válido. No se facilita usuario o contraseña ficticia para la base real.
4. Para iniciar:

```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Visita http://127.0.0.1:8000 y autentícate. Los endpoints documentados están en http://127.0.0.1:8000/docs. El servidor heredado ejecuta migraciones de esquema y tareas al arrancar; utiliza una copia de prueba, no producción. Para generación de PDF, configura Word o LibreOffice según el entorno. Las plantillas oficiales del servidor se incluyen, pero los archivos privados de expedientes y firmas previamente registrados deben restaurarse aparte, con permisos y rutas correctas. No se ha comprobado su existencia.

## C. Funcionalidades y alcance

- Referencia: paleta `#0F294A`, `#1A365D`, `#0284C7`, `#0D9488`, fondos claros, componentes compactos, sidebar responsive, modales de alta/edición y panel lateral de perfil. `DESIGN_STITCH.md` conserva el sistema visual de referencia.
- Interfaz: inicio, convocatorias, proyectos, actividades específicas, voluntariado, evaluaciones, trazabilidad, reportes, notificaciones, personal, roles, catálogos y auditoría. Ocultamiento de módulos por rol (los permisos reales siempre deben aplicarse en el servidor).
- Los listados operativos consultan los endpoints especializados de la V93, no la API antigua de proyectos/documentos. Los formularios conectados se construyen desde OpenAPI, con controles para fechas, catálogo, equipos, cronograma, presupuesto y adjuntos; los criterios de evaluación se obtienen del servidor. Algunos campos de fichas complejas son objetos JSON aún no rediseñados. Las acciones avanzadas dependen de permisos/estado y de los documentos existentes. Las etapas visuales son orientativas; los estados reales vienen del servidor.
- La pantalla de reportes consulta el dashboard filtrado y exporta Excel desde el backend; la tabla de detalle usa los listados visibles. La pantalla de inicio calcula recuentos a partir de estos listados; no equipara participantes con personas únicas ni inventa horas.
- El perfil consulta certificados emitidos del usuario autenticado, sin usar un identificador proporcionado por el navegador.
- Se deshabilitó el montaje público de uploads y los routers antiguos de documentos/proyectos debido a los riesgos advertidos en el análisis. Se endureció el acceso a listado de personas y el permiso administrativo heredado. El backend restante debe pasar una auditoría completa antes de exponerse a Internet.

## D. Pendientes de la primera integración

- Probar con MySQL restaurado, roles reales de prueba, documentos oficiales y los recorridos completos de las tres modalidades. No se han ejecutado pruebas con MySQL en este entorno; la existencia de un endpoint no garantiza su funcionamiento.
- Rediseñar formularios complejos del Anexo 12 (tutor, voluntario, seguro, discapacidad), selector de firmas existentes, consolidación y visualización avanzada de evidencias; completar registro y validación de jornadas individuales, convalidación externa, FUT, presupuesto ejecutado y seguimiento docente semana 17. Los routers antiguos desactivados incluían la operación de jornadas; se requiere un endpoint especializado autorizado para esa función. No se deben simular estos procesos en producción.
- Revisar permisos de detalle de personas y expedientes, descargas, acceso a datos de salud/biometría, almacenamiento persistente, políticas de retención, tokens y configuración HTTPS. No publicar en nube todavía.
- Resolver diferencias del artículo 14 (32 h) y Anexo 4 (64 h), validar límites de equipo y período, subsanaciones, obligatoriedad del acto resolutivo, jornadas duplicadas, mínimos de certificación e integridad de datos. No se modificaron automáticamente los datos del respaldo ni las reglas normativas ambiguas.
- La demo no representa la información real de UNAB; es un modo visual separado. No pretende replicar a nivel de píxel todas las pantallas de Stitch. Las pruebas realizadas se describen en VERIFICACION.md.

### Actualización V2: formularios institucionales Stitch
Los registros y formularios de etapas se muestran dentro del área principal del módulo. Se conserva el menú lateral y se vuelve al listado o detalle al cancelar o completar la operación. Los formularios de convocatorias y el panel de perfil conservan sus diálogos de referencia. El avance indica los campos obligatorios de la interfaz completados, no una aprobación del expediente. El borrador es temporal durante la sesión de la página y excluye los adjuntos (hay que seleccionarlos de nuevo). Los campos y criterios utilizan los contratos del backend; el modo demostración utiliza ejemplos ficticios. Consulte VERIFICACION.md.

### V3: formularios de proyectos por perfil
En la pantalla de acceso se puede elegir **Demo docente** o **Demo estudiante** para comprobar la sección de equipo sin MySQL. En el modo real se usa el tipo de persona de la cuenta autenticada, no un selector de rol. El segundo corresponsable es opcional y cada persona requiere su propia firma. Los borradores en memoria no guardan archivos adjuntos. La validación nueva requiere completar las firmas y los grupos incluso al subsanar un expediente anterior. Usar una copia de prueba de MySQL para verificar el ciclo real.

## V4 — Perfil de usuario según Stitch

Pulsa el avatar de la cabecera. Se abre el panel lateral sin reemplazar el contenido de la pestaña; X, Escape, fondo o el mismo avatar lo cierran. Incluye datos personales/académicos, desglose de horas de certificados emitidos, historial, descarga de PDF individual existente y edición del contacto propio. No crea una constancia consolidada oficial ni modifica el esquema MySQL. El logo UNAB se utiliza como avatar por defecto. Para mostrar un porcentaje de meta real, configura `RSU_PROFILE_GOAL_HOURS` en `.env` únicamente si RSU ha confirmado la meta; con 0 se muestra el número de certificados, no un porcentaje de cumplimiento. La demostración muestra 120 h ficticias. Las descargas requieren los PDF físicos en las carpetas privadas configuradas; rutas heredadas de otro equipo deben migrarse.

## V5 — Búsqueda dinámica de personas

Los campos de integrantes en proyectos, actividades específicas y voluntariado muestran coincidencias al escribir DNI, carnet/código universitario o nombre. Se filtran inmediatamente los datos disponibles y se consulta la API después de 180 ms de pausa; no se requiere un botón de búsqueda. Las coincidencias exactas de identificador tienen prioridad. Pulsa el resultado para elegir la persona; con Enter se elige una coincidencia única. La lista conserva el diseño Stitch y los límites por tipo de integrante de V3. Cambiar a otra persona en el formulario de proyecto elimina su firma anterior. Los datos de demostración son ficticios: por ejemplo, DNI 91000001 y carnet E001 corresponden al estudiante de prueba 1.

No se modifica el esquema SQL. La búsqueda real requiere sesión autenticada y conexión al backend/MySQL. Consultar VERIFICACION.md para el alcance de las pruebas.
