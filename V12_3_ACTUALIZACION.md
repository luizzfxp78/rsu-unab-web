# V12.3 — Confirmación de registros, firmas y fechas

Base: V12.2. Se conservan las variables de Render, TiDB, R2 y la ruta /api/v1/live. No se agrega ninguna tabla ni se modifica el esquema SQL. No sustituir el archivo .env ni incluir credenciales.

## Cambios
- Los envíos mediante la API de escritura muestran una ventana de carga, resultado y motivo del error. La validación HTML y los formularios principales identifican el campo cuando se dispone de esa información. Un error interno sin detalle requiere consultar Logs; si se pierde la conexión, verificar el listado antes de reenviar, pues una operación puede haberse guardado.
- Firma de participación: primero se selecciona a la persona. Si existe una firma válida disponible, se restaura desde almacenamiento privado y se muestra su vista previa; se exige confirmar que el titular autorizó su reutilización. Si no hay una firma accesible o el archivo antiguo se perdió, se solicita adjuntar una nueva. Se limpia la firma al cambiar de persona. Se limita la recuperación al titular, al usuario que subió previamente la firma o a administración/dirección RSU; no se permite acceder libremente a firmas ajenas. No se reutilizan las firmas institucionales de autoridades por esta vía. La imagen no equivale a una firma digital certificada.
- Proyectos RSU: se calcula fecha de término = inicio + 112 días naturales en registro nuevo, y el backend recalcula independientemente del navegador. No se modifican expedientes antiguos ni los plazos de actividades específicas y voluntariado.
- Actividades específicas: se solicitan firmas de todo el equipo; el responsable tiene su propio recuadro.
- Voluntariado: se solicita la firma de cada integrante en el plan y se conserva el Anexo 12 individual; la API conserva compatibilidad con clientes anteriores que completan firmas en dicho anexo.
- Ajuste del espacio entre lupa y texto en filtros de búsqueda.

## Despliegue
1. Conservar copia del repositorio V12.2 y de los datos. Descomprimir el parche en la raíz del repositorio existente.
2. Ejecutar `git status` y `git add app/api/v1/endpoints/people.py app/api/v1/endpoints/project_lifecycle.py app/api/v1/endpoints/specific_activities.py app/api/v1/endpoints/volunteer_workflow.py app/services/participant_signatures.py web/assets/app.js web/assets/feedback.js web/assets/style.css web/assets/roles.js web/assets/profile.js web/assets/trace.js web/index.html V12_3_ACTUALIZACION.md`.
3. Ejecutar `git diff --cached --stat`, revisar archivos, salir con Q si aparece END, y ejecutar `git commit -m "V12.3 - Confirmaciones firmas y fechas"` y `git push origin main`.
4. Revisar Render: Deploy succeeded | Live. Recargar navegador con Ctrl+F5. No cambiar Health Check ni variables.

## Pruebas y límites
Se comprobó sintaxis de Python y JavaScript, tres casos de fecha y cinco pruebas aisladas de firmas (imagen, ámbito de autorización, acceso propio, archivo desaparecido, imagen inválida). No se completó una prueba visual en Chromium por restricciones de navegación y tiempo de ejecución. La integración contra TiDB, Render y R2 reales sigue pendiente. Probar con datos ficticios: registro correcto, campo obligatorio, error 422, cambio de integrante, firma nueva, firma recuperada, fecha final y PDF. Revisar que los archivos aparezcan en R2. No se migran archivos perdidos ni se acredita consentimiento real por el mero hecho de guardar una imagen.
