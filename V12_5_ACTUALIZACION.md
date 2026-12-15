# V12.5 — Actividades específicas e inscripciones

Base: RSU_UNAB_WEB_STITCH_V12_4. Mantiene las integraciones R2/TiDB y el flujo existente de aprobación y certificación.

## Reglas implementadas
- Convocatoria de actividades específicas abierta y dentro de las fechas de Lima; ya no se crea automáticamente al arrancar. Al activar una convocatoria de esta modalidad se conservan las fechas configuradas. Si hay varias vigentes, se utiliza inicialmente la más reciente; el backend valida la convocatoria asociada.
- Docente responsable: hasta 8 docentes corresponsables y hasta 40 estudiantes colaboradores. Estudiante responsable: exactamente 1 docente asesor y hasta 15 estudiantes colaboradores. Los colaboradores son opcionales al presentar el plan. Los corresponsables de docente son opcionales (máximo 8).
- Un docente solo puede pertenecer a una actividad específica no declarada no presentada, considerando todos sus roles, sin un reinicio automático por periodo. Esta es la interpretación literal aplicada; si la universidad requiere un límite por semestre o año, debe ajustarse la regla.
- Participación de 16 horas, no editable en formularios nuevos, informe final y certificación nueva. No se alteran certificados ya emitidos. La certificación sigue el flujo de aprobación final existente; no se incorporó un control de asistencia individual.
- No se solicita financiamiento en planes, cierres ni evaluación nueva; las convocatorias de esta modalidad almacenan monto NULL. Los modelos oficiales conservan la fila de financiamiento como No aplica, y el criterio de evaluación como N/A. No se modifica la plantilla oficial ni se borran datos financieros históricos.
- Tras la aprobación inicial completa y emisión del memorándum, comienza una ventana de 48 horas naturales; el reloj de la BD determina el cierre. Los estudiantes disponen de una sección de actividades disponibles y pueden inscribirse con su propia firma optimizada o autorizada. Los cupos incluyen los colaboradores del plan. Se impide inscripción duplicada, fuera de plazo, sin cupos o antes de la aprobación. Se requiere cerrar el plazo antes de comenzar la ejecución. Los expedientes antiguos que aún estén aprobados dentro de esa ventana también pueden aparecer.
- El Anexo 8 nuevo conserva una instantánea de IDs del equipo inicial en su contenido JSON. Los nuevos colaboradores aparecen en el equipo del expediente y en el Anexo 10. No se sobrescriben PDF históricos.

## Actualizar
1. Respaldar base de datos y repositorio; descomprimir el parche en la raíz del repositorio V12.4, reemplazando archivos. Conservar .env y .git.
2. Ejecutar `git add app web tests/test_activity_v125.py V12_5_ACTUALIZACION.md`, `git --no-pager diff --cached --stat`, `git commit -m "V12.5 - Actividades especificas e inscripciones"`, `git push origin main`.
3. Comprobar Deploy succeeded / Live en Render, recargar con Ctrl+F5. No se requieren variables ni migraciones nuevas. No reimportar la BD.
4. Crear una convocatoria de actividades específicas y activarla. Probar plan docente y estudiantil sin colaboradores, evaluación con las autoridades necesarias, listado de inscripción desde otra cuenta de estudiante, firma y cupos. Verificar rechazo de inscripción duplicada y vencida. Probar informe final y certificados.

## Alcance de verificación
10 pruebas unitarias aisladas de funciones/modelos y conexiones simuladas (incluye múltiples escenarios en una prueba), compilación Python y comprobación de sintaxis JS. No se ejecutó el backend completo ni se validaron transacciones concurrentes, PDFs, UI real o R2/TiDB/Render con credenciales reales. La instalación de prueba carece de mysql-connector-python y bcrypt. Las pruebas no sustituyen una prueba integral del flujo. La emisión de memorándums sigue requiriendo autoridades y firmas institucionales válidas.
