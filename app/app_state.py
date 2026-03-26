import json
from pathlib import Path

from app.settings import settings


class AppState:
    def __init__(self, state_path: Path = settings.state_path) -> None:
        self.state_path = state_path

    def load_last_vault_path(self) -> Path:
        try:
            payload = json.loads(self.state_path.read_text(encoding="utf-8"))
            raw_path = payload.get("last_vault_path")
            if not raw_path:
                return settings.vault_path
            return Path(raw_path)
        except (OSError, ValueError, json.JSONDecodeError):
            return settings.vault_path

    def save_last_vault_path(self, vault_path: Path) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(
            json.dumps({"last_vault_path": str(vault_path)}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
