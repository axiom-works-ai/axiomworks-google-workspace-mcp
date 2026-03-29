"""Configuration for the Google Workspace MCP server."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

CONFIG_DIR = Path.home() / ".config" / "axiomworks-google-workspace-mcp"
OAUTH_PATH = CONFIG_DIR / "google-oauth.json"
CLIENT_SECRETS_PATH = CONFIG_DIR / "client_secrets.json"

# Google API scopes
CALENDAR_SCOPES = [
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/calendar.events",
]

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.labels",
]

ALL_SCOPES = CALENDAR_SCOPES + GMAIL_SCOPES


@dataclass
class ServerConfig:
    """Server configuration."""

    oauth_credentials: dict | None = None
    calendar_enabled: bool = False
    gmail_enabled: bool = False

    @property
    def is_authenticated(self) -> bool:
        return self.oauth_credentials is not None

    @property
    def available_tool_count(self) -> int:
        count = 0
        if self.calendar_enabled:
            count += 15  # Calendar tools
        if self.gmail_enabled:
            count += 15  # Gmail tools
        return count


def ensure_config_dir() -> Path:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    return CONFIG_DIR


def load_config() -> ServerConfig:
    config = ServerConfig()
    if OAUTH_PATH.exists():
        try:
            creds = json.loads(OAUTH_PATH.read_text())
            config.oauth_credentials = creds
            scopes = creds.get("scopes", [])
            config.calendar_enabled = any("calendar" in s for s in scopes)
            config.gmail_enabled = any("gmail" in s for s in scopes)
        except (json.JSONDecodeError, OSError):
            pass
    return config


def save_oauth(credentials: dict) -> None:
    ensure_config_dir()
    OAUTH_PATH.write_text(json.dumps(credentials, indent=2))
    OAUTH_PATH.chmod(0o600)
