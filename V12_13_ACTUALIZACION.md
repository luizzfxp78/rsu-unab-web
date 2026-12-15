# V12.13 — Tabla de colaboradores de los Anexos 5 y 6

Base: V12.12. Se añade al final del PDF de los Anexos 5 (informe de avance) y 6 (informe final) una tabla con el título COLABORADORES DEL PROYECTO DE RSU y las cinco columnas de la referencia: apellidos y nombres, correo institucional, código de estudiante, DNI y firma.

- Se incluye una fila por colaborador activo del expediente. No se añade al responsable ni a los corresponsables en esta tabla; se mantienen sus firmas en el cuerpo del informe.
- Se consultan los campos institucionales reales de TiDB y las firmas del mismo expediente. Se prioriza una firma del propio colaborador registrada en el anexo y, si no existe o no se puede recuperar, la del Anexo 2. No se usa la firma de otra persona ni se sustituye por una firma actualizada de perfil.
- Los datos faltantes muestran «No registrado»; las firmas faltantes, «Firma no disponible».
- La tabla se añade en páginas A4 al final del PDF, después de las evidencias del Anexo 5. Se repiten encabezados si ocupa varias páginas. No se incluye un sello escaneado.
- Se actualiza la huella de caché para regenerar ambos PDF existentes. Los archivos ya descargados no se modifican. El Anexo 2 conserva la regla de V12.12.
- Se añade selección estricta por persona en las firmas de responsables de los informes 5/6 para evitar asignaciones por posición a firmantes vacíos o ajenos.
- Sin migraciones SQL, nuevas dependencias ni variables de entorno.

## Publicación
Copiar el contenido del parche sobre la raíz del repositorio de V12.12 y ejecutar:

```powershell
git status
git add app/services/official_annex_pdf.py app/services/annex_pdf.py app/api/v1/endpoints/project_lifecycle.py tests/test_annex_v1213.py V12_13_ACTUALIZACION.md
git --no-pager diff --cached --stat
git commit -m "V12.13 - Tabla de colaboradores en anexos 5 y 6"
git push origin main
```

## Pruebas
`PYTHONPATH=. pytest -q tests/test_annex_v1213.py tests/test_annex_v129.py` — 20 pruebas superadas en el entorno local, incluida conversión real con LibreOffice, verificación de PDF, datos faltantes, paginación y caché. Pendiente validación autenticada con TiDB y R2 reales. No se modificaron datos de producción.
