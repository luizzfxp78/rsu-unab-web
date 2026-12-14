"""Private R2 storage. Existing database paths remain valid; local disk is a cache.
Only managed directories are eligible. Never expose a public bucket URL.
"""
from functools import lru_cache
from pathlib import Path
from uuid import uuid4
import logging
import mimetypes
import os

from app.core.config import get_settings

log = logging.getLogger(__name__)


def roots():
    s = get_settings()
    base = s.upload_dir.resolve().parent
    return {"uploads": s.upload_dir.resolve(),
            "private_storage": s.private_storage_dir.resolve(),
            "private_rsu_workflow": base / "private_rsu_workflow",
            "generated_pdfs_private": base / "generated_pdfs_private"}


def object_key(path):
    path = Path(path).resolve()
    for label, root in roots().items():
        try:
            rel = path.relative_to(root)
        except ValueError:
            continue
        if rel.parts:
            return f"rsu/{label}/{rel.as_posix()}"
    raise ValueError("Archivo fuera del almacenamiento privado RSU.")


@lru_cache(maxsize=1)
def client():
    import boto3
    from botocore.config import Config
    s = get_settings()
    return boto3.session.Session().client("s3", endpoint_url=s.r2_endpoint_url,
        aws_access_key_id=s.r2_access_key_id,
        aws_secret_access_key=s.r2_secret_access_key, region_name="auto",
        config=Config(signature_version="s3v4", connect_timeout=5, read_timeout=30,
                      retries={"max_attempts": 2, "mode": "standard"},
                      request_checksum_calculation="when_required", response_checksum_validation="when_required",
                      s3={"addressing_style": "path"}))


def persist(path):
    """Upload before committing the corresponding database record. Fail closed."""
    path = Path(path)
    if not path.is_file() or path.stat().st_size == 0:
        raise OSError("Archivo vacío o no disponible para guardar.")
    s = get_settings()
    if s.storage_backend == "r2":
        key = object_key(path)
        try:
            with path.open("rb") as stream:
                client().put_object(Bucket=s.r2_bucket_name, Key=key, Body=stream,
                                    ContentType=mimetypes.guess_type(path.name)[0] or "application/octet-stream")
        except Exception as exc:
            # Don't leave a failed replacement in the local cache.
            path.unlink(missing_ok=True)
            log.exception("R2: no se pudo almacenar el objeto")
            raise RuntimeError("No se pudo guardar el archivo en R2. Reintente la operación.") from exc
    return path


def restore(value):
    """Resolve legacy local/relative paths and retrieve missing cached objects.
    No remote request for an unknown path. Windows paths on Linux are not guessed.
    """
    s = get_settings()
    if not value or not str(value).strip():
        return s.upload_dir.resolve() / ".archivo_no_disponible"
    raw = Path(str(value))
    if raw.is_absolute():
        path = raw
    else:
        # Paths stored by _path_for_database are relative to the upload parent.
        path = s.upload_dir.resolve().parent / raw
        if s.storage_backend == "local" and raw.is_file():
            path = raw
    if s.storage_backend != "r2":
        return path
    try:
        key = object_key(path)
    except ValueError:
        # Prevent reading arbitrary server files from a database path.
        return s.upload_dir.resolve() / ".archivo_no_disponible"
    if path.is_file():
        return path
    from botocore.exceptions import ClientError
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{uuid4().hex}.download")
    try:
        response = client().get_object(Bucket=s.r2_bucket_name, Key=key)
        body = response["Body"]
        try:
            with temp.open("wb") as stream:
                for chunk in body.iter_chunks(chunk_size=256 * 1024):
                    stream.write(chunk)
        finally:
            body.close()
        if temp.stat().st_size != response["ContentLength"]:
            raise OSError("Descarga incompleta de R2.")
        os.replace(temp, path)
    except ClientError as exc:
        if str(exc.response.get("Error", {}).get("Code")) not in {"NoSuchKey", "404", "NotFound"}:
            raise RuntimeError("No se pudo recuperar el archivo de R2.") from exc
    finally:
        temp.unlink(missing_ok=True)
    return path
