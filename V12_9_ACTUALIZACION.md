# V12.9 — Anexos 2 y 3 de Proyectos RSU

Base: V12.8. El parche contiene dos servicios Python, la plantilla Word del Anexo 2 entregada por el usuario, las pruebas y este documento.

- Anexo 2: se usa la plantilla `PROYECTO-RSU-ANEXOS 2.docx` entregada, conservando sus encabezados, textos, títulos, sombreado y estructura de 16 semanas. Las tablas flotantes pasan a ser tablas en línea, con anchos calculados a partir de los márgenes de cada sección. Se incorporan puntos de salto de línea en cadenas largas únicamente en la representación documental. Las filas pueden crecer; el cronograma puede continuar en páginas adicionales y repite la descripción lateral cuando se divide.
- Presupuesto: se omite si no existen partidas; se generan filas reales para todas las partidas y una fila de total. No se agrupan partidas excedentes.
- Firmas: al final se genera una cuadrícula de dos columnas para todos los integrantes, incluyendo responsable, corresponsables y colaboradores. Se usa exclusivamente la firma del Anexo 2 que tenga el mismo `persona_firmante_id`, consultada por las rutas privadas existentes. No se usa una firma ajena como alternativa ni se sustituye por una firma de perfil posterior. Si la imagen no se encuentra, se indica que no está disponible en el expediente.
- Anexo 3: una fila independiente por integrante, numeración consecutiva, bordes horizontales y verticales, anchos de columnas redistribuidos y encabezados repetidos en páginas adicionales. Conserva el formato horizontal oficial.
- Caché: nueva huella de diseño específica para los anexos 2 y 3. Las descargas por las rutas de generación se regenerarán cuando detecten la huella anterior. No se cambian los datos ni se eliminan firmas o documentos históricos en R2; los PDF previamente descargados no se actualizan solos.

## Publicación (sobre V12.8)
Copiar el contenido del parche a la raíz del repositorio y aceptar reemplazos. No reemplazar `.env` ni `.git`. No hay nuevas dependencias ni migraciones de base de datos.

```powershell
git status
git add app/services/official_annex_pdf.py app/services/annex_pdf.py official_annex_templates/Anexo_02_Formato_Proyecto_RSU.docx tests/test_annex_v129.py V12_9_ACTUALIZACION.md
git --no-pager diff --cached --stat
git commit -m "V12.9 - Correccion de anexos 2 y 3"
git push origin main
```

## Validación local
`python -m pytest -q tests/test_annex_v129.py`: siete casos superados, incluyendo equipos de 8 y 18 personas, firmas ausentes, presupuesto, anchos y conversión real a PDF con LibreOffice. Revisión visual de ambos PDF de prueba con 18 integrantes y cadenas extensas sin espacios. Pendiente: prueba integral autenticada en Render con TiDB y R2 reales. No se usaron credenciales reales ni se modificó el repositorio remoto.
