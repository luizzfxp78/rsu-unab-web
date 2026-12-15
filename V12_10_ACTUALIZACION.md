# V12.10 — Voluntariado: inscripción posterior al plan aprobado

Base: V12.9. Aplicar únicamente sobre V12.9 (si se viene de otra versión, usar la aplicación completa o los parches previos en orden).

## Reglas
- El responsable presenta solo los Anexos 1 y 11, con firma y horario. No se agregan colaboradores antes de aprobar.
- La Dirección de RSU evalúa el plan (asignación correspondiente al Anexo 11); puede observarlo y recibir una subsanación. La aprobación y memorándum habilitan las inscripciones.
- El interesado puede ver los planes aprobados, horario y objetivo, y presentar su propia ficha Anexo 12 con datos personales, foto, firma y huella. Sin cupo máximo configurado; no se admite doble inscripción. El inicio de ejecución por el responsable cierra las inscripciones (no se impone plazo de 48 horas).
- Exactamente 960 minutos en el plan y en el horario declarado en el informe final; cada fecha de participación debe sumar al menos 180 minutos. Se aceptan varios turnos por día, no superpuestos. Certificados de 16 horas tras aprobación final. No hay control individual nuevo de asistencia.
- La ficha individual se guarda con su PDF en R2; el consolidado se construye bajo demanda para responsable/Dirección/administrador. El participante descarga su ficha, no la de otros. El Anexo 11 mantiene el equipo inicial (responsable).
- Los expedientes históricos sin indicador `inscripcion_posterior` conservan su flujo de evaluación. No se cambia sus fechas ni certificados existentes.
- Se usan columnas y tablas existentes; el inicio actualiza el catálogo de tipo de proyecto a 16 h mínimas y 3 h por jornada. No requiere nuevas variables ni scripts SQL manuales.

## Publicación
Descomprimir el parche en la raíz del repositorio (app, web y tests). No reemplazar .env ni .git.

```powershell
git status
git add app web tests/test_volunteer_v1210.py V12_10_ACTUALIZACION.md
git --no-pager diff --cached --stat
git commit -m "V12.10 - Voluntariado e inscripcion posterior a aprobacion"
git push origin main
```

En Render comprobar `Your service is live` y `/api/v1/live` = 200. Actualizar navegador con Ctrl+F5.

## Pruebas
15 pruebas aisladas de Python; sintaxis de archivos Python y JS; regresión de trazabilidad y descarga (14 + 9 + 10 escenarios JS). No se probó TiDB/R2 reales, ni el flujo autenticado completo en navegador ni la generación PDF final en Render. El entorno de pruebas no dispone de bcrypt y mysql-connector; las pruebas Python aíslan los modelos y funciones con AST y dobles de prueba.

Prueba manual recomendada: responsable envía un plan de cuatro días x cuatro horas; verificar que no haya oferta antes de aprobar; ingresar con Directora RSU y aprobar; otra cuenta consulta horario e inscribe su Anexo 12; comprobar segunda cuenta, duplicados y cierre al comenzar ejecución; presentar informe con horarios reales; evaluar y emitir certificado de 16 h. Verificar PDF Anexos 11, 12, 13 y certificado. Para grupos grandes, comprobar memoria/tiempos de generación masiva y cuotas de R2/Render; sin cupo de negocio no significa infraestructura ilimitada.
