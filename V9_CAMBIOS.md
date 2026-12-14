# V9 — Subsanación con observaciones en el formulario

Base: V8 (derivada de V6; no incorpora cálculo automático de horas V7).

- Al abrir un expediente observado, el responsable accede al formulario de subsanación con los datos previos.
- Se recuperan las evaluaciones del anexo correspondiente, filtradas por el ciclo de revisión más reciente. Se presentan las observaciones individuales, el evaluador y el plazo disponible, junto con accesos a cada campo.
- Anexo 4 → anexos 1–2; Anexo 7 → Anexo 6; Anexo 9 → Anexo 8. Las observaciones integrales del Anexo 10 y las generales de voluntariado se muestran como observaciones generales, sin inventar un criterio específico.
- Los campos generales protegidos en V8 conservan sus bloqueos. Una observación sobre ellos muestra una advertencia de que requieren corrección autorizada. No se habilitan cambios no autorizados.
- La edición no elimina las observaciones: la nueva presentación usa los endpoints de subsanación existentes, que preservan las revisiones. Las firmas y archivos siguen sujetos a las validaciones de V8; en particular, el formulario inicial de proyecto exige volver a adjuntar las firmas para presentar.
- No se cambia el esquema MySQL, el cálculo de horas ni los servicios documentales.

## Pruebas realizadas
- Sintaxis JavaScript (`node --check`).
- Chromium en modo demostración, cargando los archivos localmente dentro de una página aislada (el entorno bloqueó la navegación HTTP): evaluación de dos criterios, acceso a subsanación, precarga de datos, bloqueo de título, salto al campo, edición conservando el motivo, selección del ciclo vigente y mapeo de criterios final/actividad. No se detectaron errores JavaScript durante ese recorrido.
- No se ejecutó una instancia de MySQL ni se comprobó la presentación real de la revisión corregida. La integración de actividades y voluntariado se verificó mediante la estructura de sus respuestas y mapeo, no con recorridos reales completos.
