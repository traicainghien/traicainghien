"""Shared Buffer credential loading for the social autopilot scripts."""

from __future__ import annotations

import os
from pathlib import Path


def load_buffer_token() -> str:
    token = os.environ.get("BUFFER_API_KEY", "").strip()
    if token:
        return token

    project_root = Path(__file__).resolve().parent.parent
    for env_path in (project_root / ".env.local", project_root / ".env"):
        if not env_path.exists():
            continue
        for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("BUFFER_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"\'')
    return ""


BUFFER_TOKEN = load_buffer_token()
