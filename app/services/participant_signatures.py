"""Reuse participant signatures, never institutional authority signatures.
Only the signer, original uploader, or RSU administrators may retrieve a copy.
"""
import base64
from fastapi import HTTPException
from app.db.mysql import fetch_all
from app.services.object_storage import restore
from app.services.signature_images import optimize_signature

PURPOSES = ('firma', 'firma_responsable', 'firma_anexo12', 'firma_responsable_actividad', 'firma_corresponsable_actividad', 'firma_asesor_actividad', 'firma_colaborador_actividad', 'firma_colaborador_voluntariado')


def reusable_signature(person_id, user):
    if str(user.rol_sistema or '').lower() == 'vicepresidente_academico':
        raise HTTPException(403, 'No tiene permiso para registrar participantes.')
    privileged = user.persona_id == person_id or str(user.rol_sistema or '').lower() in ('administrador_rsu','director_rsu')
    scope = '' if privileged else ' AND f.subido_por=%s'
    args = (person_id, *PURPOSES) + (() if privileged else (user.persona_id,))
    rows = fetch_all('''SELECT f.archivo_url FROM rsu_workflow_file f
        JOIN persona p ON p.persona_id=f.persona_firmante_id AND p.activo=1
        WHERE f.persona_firmante_id=%s AND f.proposito IN (''' + ','.join(['%s']*len(PURPOSES)) + ')' + scope +
        ' ORDER BY f.fecha_subida DESC, f.workflow_file_id DESC LIMIT 10', args)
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
