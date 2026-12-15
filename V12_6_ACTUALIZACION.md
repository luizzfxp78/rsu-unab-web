# V12.6 — Horario, auditoría y flujo regulatorio

Base: RSU_UNAB_WEB_STITCH_V12_5. No se requiere DDL adicional ni cambiar variables de Render/R2. Los horarios se guardan como `horario` en `rsu_annex_submission.contenido_json` del Anexo 8. Se utiliza `rsu_workflow_history` existente para el registro de inscripciones e inicio de ejecución. Los demás hitos se reconstruyen a partir de revisiones, evaluaciones, memorándums y fechas registradas. No se inventan horas ni se alteran los expedientes históricos.

## Horarios de actividades específicas
- Indicar fechas generales y uno o varios turnos por fecha, hora local de Perú (HH:MM). Total obligatorio: 960 minutos. Cada turno debe estar dentro del intervalo del plan, finalizar después de iniciar el mismo día y no superponerse. Los descansos deben quedar fuera de los turnos. Hasta 64 turnos.
- El horario se muestra en el listado de inscripción, en la confirmación de inscripción, en la trazabilidad, en el criterio de plazo del Anexo 9 y en el Anexo 8 PDF de nuevas revisiones. Los datos de fecha generales previamente bloqueados siguen protegidos al subsanar.
- Las actividades históricas sin horario muestran «Horario detallado no registrado (expediente anterior)». No se impide su flujo ni se inventa un cronograma. Si se subsana un plan, debe completar el horario.

## Auditoría
- Se muestran las revisiones vigentes de Anexos 1, 8, 9 y 10. Observado → Registrado · subsanado → Aprobado (si corresponde). Para el Anexo 9, si la nueva revisión aún no tiene ficha emitida, se identifica la última ficha descargable y el estado de reevaluación pendiente. Las observaciones previas se conservan. Las decisiones nuevas actualizan el estado de las presentaciones en BD.
- Bitácora con fechas, actor cuando existe, anexos, revisiones, observaciones, memorándums, inscripción, inicio, autorización excepcional, aprobación final y certificación. Los datos históricos disponibles se muestran sin atribuir actores ausentes.

## Avance excepcional
- Solo `administrador_rsu`, en Autorización con fecha de aprobación y memorándum PDF registrado. Confirmación explícita y motivo de 10–350 caracteres. La transición a ejecución cierra inmediatamente nuevas inscripciones, incluso si quedan vacantes. Se conserva el equipo y horario aprobado. Se registra la fecha de inicio de fase, actor y motivo, y se notifica al responsable. No se emiten certificados ni se acreditan horas automáticamente. El bloqueo transaccional coincide con el utilizado por las inscripciones.
- Flujo ordinario de 48 horas sin cambios.

## Tarjetas de etapas
En Proyectos RSU, Actividades específicas y Voluntariado, las seis tarjetas del Flujo Regulatorio del Expediente permiten mostrar y ocultar una explicación de la fase; no modifican el expediente.

## Publicación
1. Copia de seguridad del código y la BD. Aplicar el parche en la raíz de V12.5, sin reemplazar `.env` ni `.git`.
2. `git add app web tests/test_activity_v125.py tests/test_activity_v126.py tests/test_trace_v126.js V12_6_ACTUALIZACION.md`
3. `git --no-pager diff --cached --stat`
4. `git commit -m "V12.6 - Horarios auditoria y fases regulatorias"`
5. `git push origin main`. Verificar despliegue Render y recargar con Ctrl+F5.

## Pruebas
`PYTHONPATH=.:tests python tests/test_activity_v126.py` (10 pruebas de validación y autorización); `PYTHONPATH=. python tests/test_activity_v125.py` (10 pruebas anteriores); `node tests/test_trace_v126.js` (9 comprobaciones); `python -m compileall -q app`; `node --check web/assets/app.js`, `trace.js`, `registered.js`.
Pruebas aisladas con conexiones simuladas, no sustituyen pruebas integrales en TiDB/R2/Render. No se ha verificado la representación PDF real de horarios extensos ni el formulario autenticado completo. El entorno local no dispone de bcrypt para iniciar la aplicación completa.
