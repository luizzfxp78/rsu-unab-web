# RSU UNAB — V12.11

Base: V12.10. Aplicar sobre V12.10 completa; los parches no son acumulativos.

## Cambios
- Aprobación inicial de voluntariado: una única revisión de Administrador RSU o Dirección RSU, compartida para la revisión vigente (Anexo 11, o 12 en expedientes históricos). La primera decisión válida gana; el servidor serializa la evaluación y desactiva asignaciones pendientes sobrantes. Se conserva el registro del evaluador real. Ambas autoridades reciben la notificación. No se altera el esquema de evaluación final (Anexo 13: reglas previas según modalidad).
- Si la aprobación ya fue registrada pero el memorándum falló, cualquiera de las dos autoridades puede reintentar la emisión sin evaluar nuevamente. Se conserva la firma institucional de Dirección RSU y sus requisitos.
- Evaluación de Anexos 1/11 y 13: catálogo de criterios basado en los campos existentes; Sí/No obligatorio por inciso y observación específica obligatoria para cada No. FastAPI deriva el resultado y almacena los criterios, totales y observaciones. La pantalla de subsanación vincula los criterios a campos cuando corresponde; los registros protegidos requieren corrección autorizada.
- Datos registrados en el sistema en una sola columna durante la evaluación de voluntariado.
- Botón Adelantar inicio (excepción) para Administración y Dirección RSU, una vez emitido el memorándum. Solicita modalidad, fecha real y motivo. Cierra inscripciones inmediatamente, conserva el horario del plan y el equipo, registra el motivo y actor en la bitácora y notifica al responsable. No acredita horas ni omite evaluación.
- Se elimina la columna Objetivo de la tabla de voluntariados disponibles. El objetivo permanece en el plan.
- Se mantienen las 16 horas, mínimo de tres horas por fecha, inscripciones sin límite y funcionalidades anteriores.

## Publicación
Copiar el contenido del ZIP de parche al repositorio local, reemplazar archivos, mantener .env y .git. Ejecutar:

```powershell
git status
git add app/api/v1/endpoints/volunteer_workflow.py web/assets/app.js web/assets/observations.js web/assets/style.css web/assets/trace.js web/index.html tests/test_volunteer_v1210.py tests/test_volunteer_v1211.py tests/check_ui_v1211.py V12_11_ACTUALIZACION.md
git --no-pager diff --cached --stat
git commit -m "V12.11 - Evaluacion compartida e inicio anticipado de voluntariado"
git push origin main
```

No requiere cambios de entorno ni migraciones adicionales. Verificar Render y actualizar el navegador con Ctrl+F5. Los nuevos criterios se aplican a evaluaciones nuevas; no se inventan respuestas de revisiones antiguas.

## Pruebas locales
- 15 pruebas V12.10 actualizadas y 13 pruebas V12.11 aisladas; conexiones simuladas.
- 14 escenarios de avance y 9 comprobaciones de auditoría/fases de JavaScript.
- Chromium: formulario real de evaluación con API simulada, columnas verticales, selección Sí/No, observación específica, evaluación final, eliminación de columna y formulario de inicio anticipado.
- Pendiente: integración real con TiDB (incluidas concurrencia y SQL), R2, firma institucional, notificaciones, emisión de memorándum y despliegue en Render. No se han modificado la base de datos real ni el repositorio remoto.
