from __future__ import annotations

import importlib
import json
import os
import sys
from pathlib import Path
from typing import Any


class SpiderXHSAdapter:
    """Thin optional adapter around cv-cat/Spider_XHS.

    Set SPIDER_XHS_PATH to the local Spider_XHS repo root before starting the API.
    The adapter stays defensive because Spider_XHS may change function signatures.
    """

    def __init__(self) -> None:
        self.repo_path = Path(os.environ.get("SPIDER_XHS_PATH", "")).expanduser()
        self.has_env = bool(os.environ.get("SPIDER_XHS_PATH", ""))
        self.enabled = self.has_env and self.repo_path.exists() and (self.repo_path / "apis").exists()
        if self.enabled and str(self.repo_path) not in sys.path:
            sys.path.insert(0, str(self.repo_path))

    def status(self) -> dict[str, Any]:
        if not self.has_env:
            message = "SPIDER_XHS_PATH is not set. Start backend with SPIDER_XHS_PATH=/path/to/Spider_XHS."
        elif not self.repo_path.exists():
            message = f"SPIDER_XHS_PATH does not exist: {self.repo_path}"
        elif not (self.repo_path / "apis").exists():
            message = f"SPIDER_XHS_PATH is not the Spider_XHS repo root; missing apis/: {self.repo_path}"
        else:
            message = "ready"
        return {
            "enabled": self.enabled,
            "path": str(self.repo_path) if self.has_env else "",
            "message": message,
        }

    def _require_enabled(self) -> None:
        if not self.enabled:
            raise RuntimeError(self.status()["message"])

    def search_notes(self, keyword: str, limit: int, cookies: str) -> dict[str, Any]:
        self._require_enabled()
        try:
            module = importlib.import_module("apis.xhs_pc_apis")
            api_cls = getattr(module, "XHS_Apis")
            api = api_cls()
            result = api.search_some_note(keyword, limit, cookies)
            return {"ok": True, "raw": result}
        except Exception as exc:
            if isinstance(exc, ModuleNotFoundError) and exc.name == "apis":
                raise RuntimeError(self.status()["message"]) from exc
            raise RuntimeError(f"Spider_XHS search failed: {exc}") from exc

    def publish_from_payload(self, payload_path: Path, cookies: str, dry_run: bool = True) -> dict[str, Any]:
        payload = json.loads(payload_path.read_text(encoding="utf-8"))
        if dry_run:
            return {
                "ok": True,
                "dry_run": True,
                "message": "Payload is ready. Set dry_run=false only after reviewing content.",
                "payload": payload,
            }

        self._require_enabled()
        try:
            module = importlib.import_module("apis.xhs_creator_apis")
            api_cls = getattr(module, "XHS_Creator_Apis")
            api = api_cls()
            post_note = getattr(api, "post_note")
            post_data = {
                "title": payload["title"],
                "desc": payload["caption"],
                "images": payload["images"],
                "media_type": "image",
            }
            result = post_note(post_data, cookies)
            return {"ok": True, "dry_run": False, "raw": result}
        except Exception as exc:
            if isinstance(exc, ModuleNotFoundError) and exc.name == "apis":
                raise RuntimeError(self.status()["message"]) from exc
            raise RuntimeError(f"Spider_XHS publish failed: {exc}") from exc
