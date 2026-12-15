# V12.8 — Corrección de actualización de firma y cierre de expedientes

Base: V12.7. Actualización de interfaz; sin cambios de API, esquema de datos, R2 o variables de Render.

## Cambios
- El input invisible de archivos estaba posicionado de forma absoluta pero su etiqueta solo se posicionaba en `.stitch-fields`. Ahora se limita a su etiqueta en todos los formularios, incluido el perfil.
- Cancelar y X cierran la ventana de actualización de firma sin activar el selector. Escape permite cerrar esa ventana cuando no se está enviando la firma y no cierra el perfil situado detrás. Se conserva la protección de cierre de otras ventanas.
- El cierre de las tres modalidades reconoce los estados efectivos del servidor: `finalizado`, `actividad_certificada` y `voluntariado_certificado`. Las seis etapas quedan completas y el indicador muestra 100 %. Las etapas completadas tienen fondo verde y el indicador final también.
- Los expedientes interrumpidos o pendientes de certificación no se marcan como finalizados. Un proyecto histórico finalizado sin acto resolutivo registrado muestra una advertencia documental, aunque el avance del flujo sea 100 %. No se inventa ni registra un acto ni se cambia un estado en la base de datos.
- Se actualiza la versión de recursos de la interfaz a `v=128` para evitar caché de archivos previos.

## Publicación
Descomprimir el parche en la raíz del repositorio V12.7 (donde está `web/`), aceptar reemplazos. No eliminar `.git` ni `.env`.

```powershell
git status
git add web/assets/app.js web/assets/profile.js web/assets/style.css web/assets/trace.js web/index.html tests/test_trace_v128.js tests/check_ui_v128.py V12_8_ACTUALIZACION.md
git --no-pager diff --cached --stat
git commit -m "V12.8 - Correccion de firma y avance completo"
git push origin main
```

Verificar el despliegue de Render y actualizar el navegador con Ctrl+F5.

## Pruebas locales
- `node --check` para app.js, profile.js y trace.js.
- `node tests/test_trace_v128.js`: 14 escenarios (finalizados, pendientes, interrumpidos, acto histórico ausente).
- Regresión: `node tests/test_trace_v126.js` (9 comprobaciones) y `node tests/test_download_v127.js` (10 comprobaciones).
- `python tests/check_ui_v128.py`: Chromium con viewport de escritorio 1280x900 y móvil 390x844, API simulada; verifica límites del selector, cancelación, X, Escape, actualización con firma guardada, 100 % y tarjetas verdes en las tres modalidades, y descripción al pulsarlas. El test carga los recursos locales sin fuentes externas. Requiere Playwright y Chromium solo para desarrollo.

No se ha publicado la actualización ni realizado una prueba autenticada con la API, R2 o TiDB reales. Verificar la actualización efectiva de una firma de prueba y los expedientes finalizados existentes después del despliegue.
