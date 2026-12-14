from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "RSU UNAB API"
    app_env: str = "local"
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    api_prefix: str = "/api/v1"
    cors_origins: str = "*"

    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_user: str = "root"
    db_password: str = ""
    db_name: str = "rsu_unab"
    db_ssl_ca: str = ""
    db_ssl_verify: bool = False

    storage_backend: str = "local"
    r2_bucket_name: str = ""
    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_endpoint_url: str = ""
    db_pool_size: int = 6
    db_pool_wait_seconds: int = 15
    schema_init_on_start: bool = True
    notification_initial_delay_seconds: int = 45

    secret_key: str = "cambia-esta-clave-larga"
    access_token_expire_minutes: int = 480
    demo_allow_placeholder_passwords: bool = False

    rsu_profile_goal_hours: int = 0  # 0: no institutional target configured
    upload_dir: Path = Path("uploads")
    private_storage_dir: Path = Path("private_storage")
    # Ruta opcional al ejecutable soffice.exe. Puede configurarse en .env.
    libreoffice_path: str = ""
    # Orden opcional: word,libreoffice o libreoffice,word.
    pdf_converter_order: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def cors_origin_list(self) -> List[str]:
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if settings.app_env.lower() == "production":
        if len(settings.secret_key) < 40 or settings.secret_key.startswith("REEMPLAZAR"):
            raise RuntimeError("Configure SECRET_KEY aleatoria (mínimo 40 caracteres).")
        if not settings.db_password or settings.db_user.lower() == "root":
            raise RuntimeError("Configure una cuenta MySQL dedicada, no root, con contraseña.")
        if not settings.db_ssl_verify or not settings.db_ssl_ca or not Path(settings.db_ssl_ca).is_file():
            raise RuntimeError("Configure DB_SSL_VERIFY=true y el certificado CA de MySQL (DB_SSL_CA).")
        if not settings.upload_dir.is_absolute() or not settings.private_storage_dir.is_absolute():
            raise RuntimeError("Configure rutas absolutas de almacenamiento persistente.")
        if settings.cors_origins.strip() == "*":
            raise RuntimeError("CORS_ORIGINS no puede ser * en producción.")
        if settings.demo_allow_placeholder_passwords:
            raise RuntimeError("No se permiten contraseñas simuladas.")
    if settings.storage_backend not in {"local", "r2"}:
        raise RuntimeError("STORAGE_BACKEND debe ser local o r2.")
    if not 1 <= settings.db_pool_size <= 16 or not 1 <= settings.db_pool_wait_seconds <= 60:
        raise RuntimeError("Configuración de pool inválida.")
    if settings.storage_backend == "r2":
        from urllib.parse import urlsplit
        parsed = urlsplit(settings.r2_endpoint_url)
        if not all((settings.r2_bucket_name, settings.r2_access_key_id, settings.r2_secret_access_key)):
            raise RuntimeError("Configure las credenciales de R2.")
        if parsed.scheme != "https" or not parsed.hostname or not parsed.hostname.endswith(".r2.cloudflarestorage.com") or parsed.username or parsed.password or parsed.path not in {"", "/"} or parsed.query or parsed.fragment or parsed.port:
            raise RuntimeError("R2_ENDPOINT_URL debe ser el endpoint HTTPS de Cloudflare R2.")
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    (settings.upload_dir / "documents").mkdir(parents=True, exist_ok=True)
    settings.private_storage_dir.mkdir(parents=True, exist_ok=True)
    return settings
