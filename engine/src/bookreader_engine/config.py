"""Read the engine's startup settings from the environment."""

from dataclasses import dataclass
from os import getenv
from typing import Literal


@dataclass(frozen=True)
class Settings:
    """Hold the address and operating mode for one engine instance."""

    host: str = "127.0.0.1"
    port: int = 8765
    mode: Literal["local", "cloud"] = "local"

    @classmethod
    def from_env(cls) -> "Settings":
        """Read optional overrides and reject invalid values at startup."""
        host = getenv("BOOKREADER_HOST", "127.0.0.1").strip()
        port = int(getenv("BOOKREADER_PORT", "8765"))
        mode = getenv("BOOKREADER_MODE", "local")

        if not host:
            raise ValueError("BOOKREADER_HOST must be a non-empty address")
        if not 1 <= port <= 65535:
            raise ValueError("BOOKREADER_PORT must be between 1 and 65535")
        if mode not in ("local", "cloud"):
            raise ValueError("BOOKREADER_MODE must be local or cloud")

        return cls(host=host, port=port, mode=mode)
