"""Active team names, fetched in batches for already-authorized expedientes."""
from app.db.mysql import fetch_all


def project_members(project_ids):
    ids = list(dict.fromkeys(str(x) for x in project_ids if x))
    grouped = {x: [] for x in ids}
    seen = set()
    for offset in range(0, len(ids), 200):
        batch = ids[offset:offset+200]
        placeholders = ','.join(['%s'] * len(batch))
        for row in fetch_all(f"""SELECT rp.proyecto_id, rp.persona_id,
               pe.nombres, pe.apellidos, cr.nombre AS rol
          FROM rol_proyecto rp JOIN persona pe ON pe.persona_id=rp.persona_id
          JOIN catalogo_rol cr ON cr.rol_id=rp.rol_id
          WHERE rp.activo=1 AND rp.proyecto_id IN ({placeholders})
          ORDER BY CASE LOWER(cr.nombre) WHEN 'responsable' THEN 0 WHEN 'corresponsable' THEN 1 ELSE 2 END,
                   pe.apellidos, pe.nombres, rp.persona_id""", tuple(batch)):
            key = str(row['proyecto_id'])
            unique = (key, str(row['persona_id']), str(row['rol']).lower())
            if key in grouped and unique not in seen:
                seen.add(unique)
                grouped[key].append(row)
    return grouped


def attach_member_search(rows, user):
    if str(user.rol_sistema or '').strip().lower() not in {'administrador_rsu', 'director_rsu'}:
        return rows
    grouped = project_members(row.get('proyecto_id') for row in rows)
    for row in rows:
        row['equipo_busqueda'] = [f"{m['nombres']} {m['apellidos']}" for m in grouped.get(str(row.get('proyecto_id')), [])]
    return rows
