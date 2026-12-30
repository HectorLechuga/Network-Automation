from pathlib import Path
from datetime import datetime, timezone
import os

BACKUP_DIR = Path(__file__).resolve().parent.parent / "backups"

def save_configuration_backup(device, running_config):
    # Prevents empty or truncated configurations from being stored as valid backups
    if not running_config.strip():
        raise ValueError("Cannot backup an empty configuration")

    lines = [line.strip() for line in running_config.splitlines() if line.strip()]
    if lines[-1] != "end":
        raise ValueError("Configuration appears incomplete (missing 'end' marker)")
    
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")

    filename = f"{device["hostname"]}_{timestamp}.cfg"
    backup_path = BACKUP_DIR / filename

    # Restrict backup file access and prevent accidental overwrites
    file_descriptor = os.open(
        backup_path,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL,
        0o600
    )

    with os.fdopen(file_descriptor, "w", encoding="utf-8") as file:
        file.write(running_config)

    return backup_path