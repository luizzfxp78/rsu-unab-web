"""Reuse participant signatures, never institutional authority signatures.
Only the signer, original uploader, or RSU administrators may retrieve a copy.
"""
import base64
from fastapi import HTTPException
from app.db.mysql import fetch_all, fetch_one
from app.services.object_storage import restore
from app.services.signature_images import optimize_signature

PURPOSES = ('firma', 'firma_responsable', 'firma_anexo12', 'firma_responsable_actividad', 'firma_corresponsable_actividad', 'firma_asesor_actividad', 'firma_colaborador_actividad', 'firma_colaborador_voluntariado')


def reusable_signature(person_id, user):
    if str(user.rol_sistema or '').lower() == 'vicepresidente_academico' and str(user.persona_id) != str(person_id):
        raise HTTPException(403, 'No tiene permiso para registrar participantes.')
    privileged = str(user.persona_id) == str(person_id) or str(user.rol_sistema or '').lower() in ('administrador_rsu','director_rsu')
    scope = '' if privileged else ' AND f.subido_por=%s'
    args = (person_id, *PURPOSES) + (() if privileged else (user.persona_id,))
    rows = fetch_all('''SELECT f.archivo_url FROM rsu_workflow_file f
        JOIN persona p ON p.persona_id=f.persona_firmante_id AND p.activo=1
        WHERE f.persona_firmante_id=%s AND f.proposito IN (''' + ','.join(['%s']*len(PURPOSES)) + ')' + scope +
        ' ORDER BY f.fecha_subida DESC, f.workflow_file_id DESC LIMIT 10', args)
    profile = fetch_one("SELECT s.archivo_url, s.compartir_registradores FROM rsu_person_signature s JOIN persona p ON p.persona_id=s.persona_id AND p.activo=1 WHERE s.persona_id=%s", (person_id,)) if privileged or rows else None
    if profile and (privileged or (rows and profile.get("compartir_registradores"))):
        rows = [profile, *rows]
    for row in rows:
        path = restore(row['archivo_url'])
        if not path.is_file() or path.stat().st_size > 8 * 1024 * 1024:
            continue
        try:
            content = path.read_bytes()
            content = optimize_signature(content)
        except (ValueError, OSError):
            continue
        return {'firma': {'filename': 'firma_guardada.png', 'mime_type': 'image/png',
            'data_base64': base64.b64encode(content).decode('ascii'), 'label': 'Firma del integrante', 'person_id': person_id}}
    return {'firma': None}


def institutional_signature_path(director):
    if not director or not director.get('firma_url'):
        raise HTTPException(400, 'Registra la firma institucional de la Dirección de RSU en Roles y autoridades antes de emitir certificados.')
    path = restore(director['firma_url'])
    try:
        if not path.is_file():
            raise ValueError('Archivo no disponible')
        if path.stat().st_size > 8 * 1024 * 1024:
            raise ValueError('Archivo demasiado grande')
        optimize_signature(path.read_bytes(), path.name)
    except (ValueError, OSError) as exc:
        raise HTTPException(400, 'La firma institucional de la Dirección de RSU no está disponible o no es válida. Actualízala en Roles y autoridades.') from exc
    return path


def update_own_signature(item, user, share=False):
    from pathlib import Path
    from uuid import uuid4
    from app.core.config import get_settings
    from app.db.mysql import execute
    from app.services.signature_images import signature_payload
    from app.services.object_storage import persist
    content = signature_payload(item)
    folder = Path(get_settings().private_storage_dir).resolve() / 'participant_signatures'
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (uuid4().hex + '.png')
    path.write_bytes(content)
    persist(path)
    execute("""INSERT INTO rsu_person_signature (persona_id, archivo_url, compartir_registradores)
        VALUES (%s,%s,%s) ON DUPLICATE KEY UPDATE archivo_url=VALUES(archivo_url),
        compartir_registradores=VALUES(compartir_registradores), actualizado_en=NOW()""", (user.persona_id, str(path), int(share)))
    return {'ok': True}
