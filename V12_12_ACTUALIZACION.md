# V12.12 — Firmas del Anexo 2 de Proyectos RSU

Base: V12.11. Solo cambia la generación y caché del Anexo 2 y sus pruebas.

- Se incluyen únicamente las firmas del responsable y de los corresponsables registrados, si existen. El responsable único se centra, dos firmantes se muestran lado a lado y el tercer firmante se centra debajo.
- Los colaboradores permanecen en la lista de participantes del Anexo 2 y en el Anexo 3. Sus firmas no se eliminan de TiDB/R2 ni se cambia su registro en el formulario.
- Se usa la firma vinculada a la persona en el expediente; si falta, se muestra un aviso sin sustituirla por la de otra persona.
- Se conserva la plantilla Word, cronograma de 16 semanas y presupuesto. La caché del Anexo 2 cambia de versión para que nuevas descargas se regeneren. Los PDF ya descargados no cambian.
- Las firmas de colaboradores ya no intervienen en la recuperación ni en la huella de archivos del Anexo 2. No se eliminan objetos históricos en R2.

## Publicar

Descomprimir el parche en la raíz del repositorio que contiene `app/` (base V12.11), reemplazando los archivos. Conservar `.git` y `.env`.

```powershell
git status
git add app/services/official_annex_pdf.py app/services/annex_pdf.py tests/test_annex_v129.py V12_12_ACTUALIZACION.md
git --no-pager diff --cached --stat
git commit -m "V12.12 - Firmas de responsables en Anexo 2"
git push origin main
```

No requiere cambios de variables de entorno, SQL ni configuración de R2. Tras el despliegue, volver a descargar el Anexo 2.

## Verificación

`python -m pytest -q tests/test_annex_v129.py`: 11 pruebas superadas, incluyendo conversión real con LibreOffice de Anexos 2 y 3, equipos de 8 y 18 integrantes, uno/dos/tres firmantes, firma faltante, caché y cronograma. Se revisaron visualmente las páginas finales de firmas de los PDF de responsable único y responsable con dos corresponsables. Los datos de prueba son ficticios. Pendiente validación con las firmas y expedientes reales en Render/R2.
