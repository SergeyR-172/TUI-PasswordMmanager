import base64
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from .settings import settings


@dataclass
class VaultEntry:
    name: str
    username: str
    secret: str
    notes: str = ""


@dataclass(frozen=True)
class VaultOpenRequest:
    password: str
    vault_path: Path = settings.vault_path


class VaultStorage:
    _PBKDF2_ITERATIONS = 480_000

    def __init__(self, vault_path: Path = settings.vault_path):
        self.vault_path = vault_path
        self.entries: List[VaultEntry] = []
        self._fernet: Fernet | None = None
        self._salt: bytes | None = None

    @classmethod
    def open(cls, request: VaultOpenRequest) -> "VaultStorage":
        storage = cls(vault_path=request.vault_path)
        storage.unlock(request.password)
        return storage

    @property
    def is_unlocked(self) -> bool:
        return self._fernet is not None

    def unlock(self, password: str) -> None:
        normalized_password = password.strip()
        if not normalized_password:
            raise ValueError("Master password cannot be empty")

        if not self.vault_path.exists():
            self._create_new_vault(normalized_password)
            return

        try:
            payload = json.loads(self.vault_path.read_text(encoding="utf-8"))
            salt = base64.b64decode(payload["salt"])
            encrypted_data = payload["data"].encode("utf-8")
        except (KeyError, OSError, ValueError, json.JSONDecodeError) as error:
            raise ValueError("Vault file is corrupted") from error

        fernet = self._build_fernet(normalized_password, salt)

        try:
            decrypted_data = fernet.decrypt(encrypted_data)
        except InvalidToken as error:
            raise ValueError("Invalid master password") from error

        try:
            raw_entries = json.loads(decrypted_data.decode("utf-8"))
            self.entries = [VaultEntry(**entry) for entry in raw_entries]
        except (TypeError, ValueError, json.JSONDecodeError) as error:
            raise ValueError("Vault file is corrupted") from error

        self._salt = salt
        self._fernet = fernet

    def save(self) -> None:
        if self._fernet is None:
            raise ValueError("Vault is locked")
        if self._salt is None:
            raise ValueError("Vault metadata is missing")

        serialized_entries = json.dumps(
            [asdict(entry) for entry in self.entries],
            ensure_ascii=False,
            indent=2,
        ).encode("utf-8")
        encrypted_data = self._fernet.encrypt(serialized_entries).decode("utf-8")

        self.vault_path.parent.mkdir(parents=True, exist_ok=True)
        self.vault_path.write_text(
            json.dumps(
                {
                    "salt": base64.b64encode(self._salt).decode("utf-8"),
                    "data": encrypted_data,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    def add_entry(self, entry: VaultEntry) -> None:
        self.entries.append(entry)
        self.save()

    def update_entry(self, index: int, entry: VaultEntry) -> None:
        self._validate_index(index)
        self.entries[index] = entry
        self.save()

    def delete_entry(self, index: int) -> None:
        self._validate_index(index)
        del self.entries[index]
        self.save()

    def _create_new_vault(self, password: str) -> None:
        salt = os.urandom(16)
        self._salt = salt
        self._fernet = self._build_fernet(password, salt)
        self.entries = []
        self.save()

    def _validate_index(self, index: int) -> None:
        if index < 0 or index >= len(self.entries):
            raise IndexError("Vault entry index is out of range")

    @classmethod
    def _build_fernet(cls, password: str, salt: bytes) -> Fernet:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=cls._PBKDF2_ITERATIONS,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))
        return Fernet(key)
