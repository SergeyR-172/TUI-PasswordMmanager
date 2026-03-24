from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_dir: Path = Path.cwd()
    vault_path: Path = Path.cwd() / "vault/vault.bin"


settings = Settings()
