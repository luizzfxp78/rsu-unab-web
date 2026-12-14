# V10 — Gestión de roles y autoridades

Base: V9. Mantiene las modificaciones anteriores (sin el cálculo de horas de V7).

Ruta: Administración → Roles y Autoridades. Disponible con roles administrador_rsu y director_rsu según el control existente del backend.

- Nueva designación con selector dinámico por nombres, DNI y código docente, utilizando el padrón de docentes/administrativos activos de `/roles-autoridades/resumen`.
- Selector de rol y denominación Director/Directora RSU; ambas denominaciones comparten `director_rsu`.
- Facultad obligatoria para director_facultad; fechas, oficina y resolución de designación.
- Crear cuenta o reactivar cuenta cuando corresponde; el backend conserva su política de contraseñas.
- Editar asignaciones, activar/desactivar, consultar y reemplazar firmas; si no se carga una nueva firma, se conserva la anterior. La persona de una designación existente no se puede cambiar: desactivar y crear una nueva para no sustituir su titular.
- Firmas PNG/JPEG/WEBP, hasta 8 MiB y 16 millones de píxeles; comprobación de imagen en servidor. Se guardan en uploads/authority_signatures (o upload_dir configurado); las nuevas firmas se guardan con nombres únicos. El acceso al archivo es autenticado y requiere permisos administrativos. El perfil y firma de autoridad son por persona, no por cada asignación, según el esquema existente. Guardar el respaldo de archivos además de MySQL.
- Catálogo de roles: creación y edición; los códigos reservados no se modifican en la interfaz. Un nuevo código no otorga automáticamente permisos de acceso.
- No se cambia el esquema SQL. No se modifica la generación de documentos ni se certifica su resultado; los generadores existentes usan el perfil de autoridad según sus propias reglas.

## Verificación
Pruebas de interfaz Chromium con datos ficticios: búsqueda por código/DNI, aviso por cargo ocupado, desactivación, creación de designación, carga y vista previa, edición conservando firma, visualización de firma y creación de rol. Sin errores JavaScript durante este recorrido. Prueba aislada del método de almacenamiento de firmas: formato, base64, tamaño, rechazo de imágenes falsas y conservación de archivos anteriores. Sintaxis Python y JS comprobada. No se ejecutó el servidor completo contra MySQL; faltan dependencias mysql-connector-python y bcrypt en el entorno de comprobación (incluidas en requirements.txt). Los datos de demostración no se guardan después de recargar. Las capturas son de demostración.
