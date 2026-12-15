import asyncio

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from starlette.concurrency import run_in_threadpool

from app.api.v1.router import api_router
from app.api.v1.endpoints.websockets import router as websocket_router
from app.core.config import get_settings
from app.core.security import decode_token
from app.db.workflow_schema import ensure_workflow_schema
from app.db.project_lifecycle_schema import ensure_project_lifecycle_schema
from app.db.notification_schema import ensure_notification_schema
from app.db.specific_activity_schema import ensure_specific_activity_schema
from app.db.volunteer_schema import ensure_volunteer_schema
from app.db.governance_schema import ensure_governance_schema
from app.services.notification_jobs import notification_reminder_loop
from app.services.audit_service import record_audit_event
from app.services.password_security_audit import audit_stored_password_hashes
from app.services.worker import bind_worker
from app.services.websocket_manager import ws_manager

settings = get_settings()
_notification_task: asyncio.Task | None = None

app = FastAPI(
    title=settings.app_name,
    version="12.7.0",
    docs_url=None if settings.app_env.lower() == "production" else "/docs",
    redoc_url=None if settings.app_env.lower() == "production" else "/redoc",
    description="Servidor REST + WebSocket para la intranet web RSU UNAB.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_prefix)
app.include_router(websocket_router)


@app.middleware("http")
async def audit_write_operations(request: Request, call_next):
    """Registra altas, ediciones y eliminaciones realizadas por usuarios autenticados."""
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    if request.url.path.startswith(settings.api_prefix) or request.url.path == "/":
        response.headers["Cache-Control"] = "no-store"
    method = request.method.upper()
    path = request.url.path
    should_audit = (
        method in {"POST", "PUT", "PATCH", "DELETE"}
        and path.startswith(settings.api_prefix)
        and path not in {f"{settings.api_prefix}/auth/login"}
        and 200 <= int(response.status_code) < 400
    )
    if should_audit:
        token = ""
        authorization = str(request.headers.get("authorization") or "")
        if authorization.lower().startswith("bearer "):
            token = authorization.split(" ", 1)[1].strip()
        usuario_id = None
        if token:
            try:
                usuario_id = str(decode_token(token).get("sub") or "") or None
            except Exception:
                usuario_id = None
        route = request.scope.get("route")
        route_name = getattr(route, "name", None)
        try:
            await run_in_threadpool(
                record_audit_event,
                usuario_id=usuario_id,
                method=method,
                path=path,
                status_code=int(response.status_code),
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
                detail=str(route_name or "Operación completada"),
            )
        except Exception:
            # La auditoría nunca debe invalidar una operación ya confirmada.
            pass
    return response

# Permite servir archivos centralizados si más adelante quieres mostrarlos desde la red local.
WEB = Path(__file__).resolve().parent.parent / "web"
app.mount("/assets", StaticFiles(directory=str(WEB / "assets")), name="web-assets")


@app.on_event("startup")
async def initialize_workflow_schema() -> None:
    # Extiende de manera compatible la base original con el detalle editable de anexos y evaluaciones.
    global _notification_task
    bind_worker()
    ws_manager.bind_loop()
    def initialize():
        if settings.schema_init_on_start:
            ensure_workflow_schema()
            ensure_project_lifecycle_schema()
            ensure_notification_schema()
            ensure_specific_activity_schema()
            ensure_volunteer_schema()
            ensure_governance_schema()
        audit_stored_password_hashes()
    await run_in_threadpool(initialize)
    _notification_task = asyncio.create_task(notification_reminder_loop())


@app.on_event("shutdown")
async def stop_notification_jobs() -> None:
    global _notification_task
    if _notification_task is not None:
        _notification_task.cancel()
        try:
            await _notification_task
        except asyncio.CancelledError:
            pass
        _notification_task = None


@app.get(settings.api_prefix + "/live", include_in_schema=False)
async def liveness():
    # No DB, R2 or file I/O. Only verifies the ASGI process can respond.
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def root():
    return FileResponse(WEB / "index.html")


from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from app.api.deps import get_current_user
from app.schemas.auth import AuthUser
from app.db.mysql import fetch_all, fetch_one, execute
from app.services.download_filenames import certificate_download_filename, project_download_filename


@app.get(settings.api_prefix + "/web/perfil-certificados")
def web_profile_certificates(user: AuthUser = Depends(get_current_user)):
    rows = fetch_all("""SELECT c.certificado_id,c.proyecto_id,p.titulo,c.horas_certificadas,c.fecha_emision,
        c.codigo_verificacion, tp.nombre AS modalidad, pa.nombre AS periodo
        FROM certificado c JOIN proyecto p ON p.proyecto_id=c.proyecto_id
        JOIN catalogo_estado ce ON ce.catalogo_estado_id=c.estado_id
        JOIN convocatoria cv ON cv.convocatoria_id=p.convocatoria_id
        JOIN tipo_proyecto tp ON tp.tipo_proyecto_id=cv.tipo_proyecto_id
        JOIN periodo_academico pa ON pa.periodo_academico_id=p.periodo_academico_id
        WHERE c.persona_id=%s AND LOWER(ce.nombre)='emitido'
        ORDER BY c.fecha_emision DESC, c.certificado_id DESC""", (user.persona_id,))
    # Count each issued participation only once; use the latest issued record per participation.
    # The actual database has no unique constraint for (persona, proyecto).
    unique = {}
    for r in rows:
        unique.setdefault(r["proyecto_id"], r)
    return {"horas": sum(float(r.get("horas_certificadas") or 0) for r in unique.values()), "certificados": list(unique.values())}


@app.get(settings.api_prefix + "/web/perfil")
def web_profile(user: AuthUser = Depends(get_current_user)):
    details = fetch_one("""SELECT c.email_personal,c.email_institucional,c.telefono,c.direccion,
        COALESCE(d.codigo_docente,e.codigo_estudiante,af.codigo_institucional) AS codigo_institucional,
        COALESCE(dd.facultad,de.facultad,da.facultad) AS facultad,
        COALESCE(dd.carrera,de.carrera,da.carrera,a.area) AS departamento,
        COALESCE(d.categoria,a.cargo,af.tipo_vinculo) AS categoria
        FROM persona p LEFT JOIN contacto c ON c.persona_id=p.persona_id
        LEFT JOIN docente d ON d.persona_id=p.persona_id
        LEFT JOIN estudiante e ON e.persona_id=p.persona_id
        LEFT JOIN administrativo a ON a.persona_id=p.persona_id
        LEFT JOIN rsu_person_affiliation af ON af.persona_id=p.persona_id
        LEFT JOIN departamento_academico dd ON dd.departamento_academico_id=d.departamento_academico_id
        LEFT JOIN departamento_academico de ON de.departamento_academico_id=e.departamento_academico_id
        LEFT JOIN departamento_academico da ON da.departamento_academico_id=af.departamento_academico_id
        WHERE p.persona_id=%s LIMIT 1""", (user.persona_id,)) or {}
    period = fetch_one("SELECT nombre FROM periodo_academico WHERE activo=1 ORDER BY fecha_inicio DESC LIMIT 1") or {}
    return {**user.model_dump(), **details, **web_profile_certificates(user),
            "periodo_activo":period.get("nombre"), "meta_horas":settings.rsu_profile_goal_hours if settings.rsu_profile_goal_hours > 0 else None}


class OwnContactUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email_personal: str | None = Field(default=None,max_length=150)
    telefono: str | None = Field(default=None,max_length=15)
    direccion: str | None = Field(default=None,max_length=255)


@app.patch(settings.api_prefix + "/web/perfil/contacto")
def web_update_contact(data: OwnContactUpdate, user: AuthUser = Depends(get_current_user)):
    import re
    values = {k: (v.strip() or None) if v is not None else None for k,v in data.model_dump(exclude_unset=True).items()}
    if not values:
        raise HTTPException(400, "No se proporcionaron cambios.")
    if values.get("email_personal") and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",values["email_personal"]):
        raise HTTPException(422, "Correo personal inválido.")
    keys = list(values) # only fields defined by OwnContactUpdate
    execute("INSERT INTO contacto (persona_id,"+",".join(keys)+") VALUES ("+",".join(["%s"]*(len(keys)+1))+") ON DUPLICATE KEY UPDATE "+",".join(k+"=%s" for k in keys),
            (user.persona_id,*values.values(),*values.values()))
    return {"ok":True,**values}


@app.get(settings.api_prefix + "/web/perfil/certificados/{certificate_id}/descargar")
def web_download_own_certificate(certificate_id: str, user: AuthUser = Depends(get_current_user)):
    row = fetch_one("""SELECT c.archivo_url,c.proyecto_id,p.titulo FROM certificado c
        JOIN proyecto p ON p.proyecto_id=c.proyecto_id JOIN catalogo_estado ce ON ce.catalogo_estado_id=c.estado_id
        WHERE c.certificado_id=%s AND c.persona_id=%s AND LOWER(ce.nombre)='emitido'""", (certificate_id,user.persona_id))
    if not row or not row.get("archivo_url"):
        raise HTTPException(404,"Certificado emitido no disponible.")
    from app.api.v1.endpoints.project_lifecycle import _resolve_database_path
    path = _resolve_database_path(row['archivo_url']).resolve()
    roots = [(settings.upload_dir.resolve().parent / 'private_rsu_workflow').resolve(),
             (settings.upload_dir.resolve() / 'private_specific_activities').resolve(),
             (settings.private_storage_dir.resolve() / 'voluntariados').resolve()]
    if not any(path.is_relative_to(root) for root in roots) or not path.is_file() or path.suffix.lower() != '.pdf':
        raise HTTPException(404,"No se encontró el PDF. Solicite a RSU recuperar el archivo original.")
    return FileResponse(path,filename=project_download_filename(str(row['proyecto_id']), '.pdf', 'certificado'),media_type='application/pdf')
