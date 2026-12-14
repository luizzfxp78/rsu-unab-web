# V11 — Corrección de apertura de convocatorias
Base: V10. No modifica el backend, el esquema MySQL ni los registros.
- En apiForm(), se exige un tipo de expediente y un detalle válidos antes de consultar observaciones. En formularios ajenos a expedientes, ambos tipos podían ser undefined y la comparación permitía acceder a meta[undefined].path.
- Se invalida el catálogo de convocatorias activas después de crear, editar, activar o cerrar una convocatoria.
- Botón Guardar convocatoria y validación de fechas en la interfaz.
- index.html incluye una versión de app.js para evitar reutilizar la caché anterior.
- Pruebas: node --check y seis casos de regresión de la condición exacta. No se pudo completar la prueba de navegación en Chromium por restricciones del entorno; no se probó MySQL real.
Para actualizar una instalación existente, sustituir únicamente web/assets/app.js y web/index.html (mantener .env y almacenamiento privado). Reiniciar y recargar con Ctrl+F5.
