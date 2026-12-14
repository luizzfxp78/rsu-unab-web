# RSU UNAB — V12 | Base de despliegue

Versión derivada de V11. Sin acceso de demostración: se requiere inicio de sesión con una cuenta MySQL existente. Conserva el diseño Stitch, el flujo de V6 para horas, observaciones, roles y firmas. No modifica el esquema por esta actualización (el backend heredado sí ejecuta sus migraciones al arrancar).

## Inicio local (Windows)

Copiar `.env.example` a `.env`, configurar MySQL y SECRET_KEY. Si actualizas una instalación V11, conserva su `.env` local y las carpetas privadas. Usa una copia de prueba. Ejecutar `INICIAR_WEB.bat` o, desde PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Abrir http://127.0.0.1:8000. No usar el servidor HTTP estático ni el antiguo DEMO_WINDOWS.bat.

## Publicación

Lee `PUBLICACION_RENDER.md` antes de subir archivos o datos. El Dockerfile instala LibreOffice en Linux para convertir documentos Word a PDF; el servidor escucha en `0.0.0.0:$PORT` y usa un único worker. La configuración remota se proporciona en el panel del alojamiento. No se incluyen bases de datos, credenciales, firmas ni respaldos privados. `.gitignore` y `.dockerignore` excluyen los archivos locales habituales; revisar siempre el contenido antes de publicar, incluso si el repositorio es privado.

**Base de despliegue para piloto, no certificación de producción.** No se ha ejecutado el contenedor remoto ni se ha validado una instancia real de MySQL. Se requieren pruebas de permisos, documentos, almacenamiento, restauración y flujos antes de permitir datos reales. La generación de documentos depende de las plantillas y del conversor; las fuentes de Linux pueden modificar la distribución respecto a Word.

## Historial

`HISTORIAL_V1_A_V5.md`, `V6_CAMBIOS.md`, `V8_CAMBIOS.md` a `V11_CAMBIOS.md` y `VERIFICACION.md` documentan versiones anteriores. Sus referencias a la demostración son históricas y ya no aplican a V12. `V12_CAMBIOS.md` describe las pruebas de esta actualización.
