from dataclasses import dataclass
from typing import List

from cryptography.fernet import Fernet
from pathlib import Path


APP_DIR = Path.cwd()
VAULT_PATH = APP_DIR / "vault.bin"

@dataclass
class VaultEntry:
    name: str
    username: str
    secret: str
    notes: str = ""


@dataclass(frozen=True)
class VaultOpenRequest:
    password: str
    vault_path: Path = VAULT_PATH

class VaultStorage:
    def __init__(self, vault_path: Path = VAULT_PATH):
        self.vault_path = vault_path
        self.entries: List[VaultEntry] = []
        self._fernet: Fernet | None = None

    @classmethod
    def open(cls, request: VaultOpenRequest) -> "VaultStorage":
        storage = cls(vault_path=request.vault_path)
        storage.unlock(request.password)
        return storage

    def unlock(self, password: str) -> None:
        normalized_password = password.strip()
        if not normalized_password:
            raise ValueError("Master password cannot be empty")

        # TODO: unlock logic
        self._fernet = None
