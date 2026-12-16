#!/usr/bin/env python3
"""Entry point for the ALTTPR Deck FastAPI backend server."""

from __future__ import annotations

import os
import uvicorn

from backend.config import AppPaths, load_app_settings


def main() -> None:
    paths = AppPaths()
    settings = load_app_settings(paths)
    host = os.environ.get("ALTTPR_DECK_HOST", "0.0.0.0")
    port = int(os.environ.get("ALTTPR_DECK_PORT", str(settings.web_port)))
    uvicorn.run("backend.app:app", host=host, port=port, log_level="info")


if __name__ == "__main__":
    main()
