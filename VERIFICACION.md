# Comprobaciones de esta entrega

- JavaScript: `node --check web/assets/app.js` — correcto.
- Python: `python -m compileall -q app` — correcto (sintaxis; no importa dependencias ni ejecuta consultas).
- Interfaz demo: Chromium headless con Playwright, HTML/CSS/JS y logo cargados en la página de prueba. Se abrió el acceso demo, Inicio y los 12 módulos restantes; se comprobó la apertura de un expediente, avance simulado, formulario de proyecto y panel de perfil. No se registraron errores JavaScript en ese recorrido.
- El acceso HTTP localhost dentro del entorno de prueba del navegador fue bloqueado por la configuración del entorno; por ello la comprobación de interfaz se realizó con los recursos incorporados en el DOM, no con una instancia del servidor FastAPI. No se verificaron los enlaces de descarga, inicio de sesión real, persistencia, reglas de backend ni generación de PDFs. MySQL no se ejecutó ni se modificó. Se debe validar el modo conectado en un equipo con las dependencias instaladas y una base de pruebas.

## V2 — Formularios en la pestaña activa
- Se revisó el HTML original de Stitch para Nuevo Proyecto y Evaluación, y las referencias de modales de convocatorias. Se trasladaron las secciones numeradas, los encabezados, los colores, el indicador de avance, el cronograma semanal y los controles Sí/No a la interfaz funcional.
- Pruebas de navegador (Chromium, recursos HTML/CSS/JS inyectados en DOM, modo demo): apertura de los tres formularios en el área central sin modal, persistencia del menú seleccionado, 16 casilleros del cronograma de proyecto, guardado y recuperación de borrador en memoria, retorno al listado, detalle de expediente en la misma pestaña, evaluación con observaciones condicionales y permanencia del modal de convocatoria. Sin excepciones JavaScript en esos recorridos.
- Los borradores son temporales en memoria, no se envían al backend; no se conservan archivos adjuntos. Se mantiene la validación de los esquemas y endpoints del backend heredado, incluidas sus limitaciones de equipo; no se han cambiado reglas normativas ni la base SQL. En producción debe validarse con MySQL y usuarios autorizados.

## V3 — Equipo de proyecto por tipo de cuenta
- Docente: cinco colaboradores propios, un corresponsable docente obligatorio con cinco colaboradores; segundo corresponsable opcional con cinco adicionales. Totales 12 o 18 personas incluido el responsable.
- Estudiante: siete colaboradores estudiantes y el responsable, total 8. Sin corresponsables.
- Firmas individuales PNG/JPG/WEBP con vista previa; 2–5 horas semanales para docentes. Búsqueda por nombre, DNI o código. No se repiten integrantes.
- Las asignaciones de colaboradores por docente se guardan en el contenido JSON de los anexos 2 y 3; se conserva la tabla rol_proyecto existente. No se requiere alterar el esquema SQL. Las subsanaciones de expedientes antiguos deben completar la nueva estructura y volver a adjuntar firmas.
- El límite de dos proyectos por semestre se comprueba para responsables y corresponsables en el backend. Pendiente comprobación integral contra MySQL real.
- Cronograma de 16 semanas en dos columnas en escritorio, una en pantallas estrechas.
- Verificaciones: sintaxis Python/JS; prueba Chromium de demostración con los dos perfiles, número de integrantes, segundo corresponsable, vista previa de firmas, columnas y recuperación de borradores (sin archivos); validaciones del backend probadas de forma aislada, sin conexión MySQL.

## V4
- Chromium, prueba offline con HTML/CSS/JS integrados: apertura al pulsar imagen, cierre por avatar/X/Escape, conservación del módulo, tres tarjetas de horas, edición de contacto en demo, acceso al historial/descarga simulada, cierre de sesión y ancho móvil. Sin errores JS en ese recorrido. Se omitió la carga externa de la fuente Inter en la prueba offline.
- Sintaxis de Python y JavaScript verificada; no se ejecutó FastAPI contra MySQL real (dependencias del servidor y base de datos no disponibles en este entorno).
- La API de perfil limita las consultas y edición a la persona autenticada. La descarga requiere certificado emitido propio y PDF dentro de las carpetas privadas permitidas. El total toma la última emisión por expediente para no duplicar horas por reemisión. No se generaron nuevos certificados oficiales ni se modificó el respaldo SQL.

## V5 — Búsqueda incremental de personas
- Sintaxis de JavaScript y Python comprobada. Se conserva el endpoint autenticado `/flujo-rsu/personas-seleccion`; se amplía la consulta parametrizada a nombre completo y se priorizan identificadores exactos y prefijos. No se cambia el esquema SQL.
- Chromium en modo demo (HTML/CSS/JS integrados): búsqueda por DNI y carnet, selección desde los resultados y mediante Enter, filtro de estudiantes/corresponsables docentes, segundo corresponsable opcional, validación de integrantes duplicados, limpieza de la firma al cambiar de persona y selección en formularios de actividades específicas y voluntariado. Sin excepciones JS en los recorridos.
- API simulada: búsqueda de una persona no incluida en el catálogo inicial y descarte de respuesta anterior que llega tarde. No equivale a prueba del SQL o de MySQL real; pendiente verificar consultas y persistencia con la base de pruebas.
