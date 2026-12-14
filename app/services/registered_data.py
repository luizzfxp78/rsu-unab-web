"""Protege los datos generales ya registrados frente a cambios desde formularios."""
from fastapi import HTTPException
from datetime import date, datetime


def _normalized(value):
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return value


def ensure_registered(data, fields):
    """No confía en valores bloqueados por el navegador. Los vacíos siguen editables."""
    for key, original in fields.items():
        if original is None or original == "" or not hasattr(data, key):
            continue
        if _normalized(getattr(data, key)) != _normalized(original):
            raise HTTPException(409, detail=f"El dato registrado '{key}' no puede modificarse en este formulario. Recarga el expediente.")
