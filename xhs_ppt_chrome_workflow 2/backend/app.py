from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from services.content_workflow import WorkflowRequest, create_workflow
from services.spider_xhs_adapter import SpiderXHSAdapter


ROOT = Path(__file__).resolve().parent
GENERATED_DIR = ROOT / "generated"
GENERATED_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="XHS PPT Workflow", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/generated", StaticFiles(directory=GENERATED_DIR), name="generated")


class GenerateBody(BaseModel):
    topic: str = Field(default="PPT封面改造")
    audience: str = Field(default="职场新人")
    post_format: str = Field(default="carousel")
    goal: str = Field(default="提高收藏率并引导关注")


class SearchBody(BaseModel):
    keyword: str = Field(default="PPT设计")
    limit: int = Field(default=10, ge=1, le=50)
    cookies: str = Field(default="")


class PublishBody(BaseModel):
    payload_path: str = Field(default="")
    cookies: str = Field(default="")
    dry_run: bool = Field(default=True)
    confirm_publish: bool = Field(default=False)


def latest_payload_path() -> Path:
    payloads = sorted(GENERATED_DIR.glob("*/publish_payload.json"), key=lambda p: p.stat().st_mtime)
    if not payloads:
        raise HTTPException(status_code=404, detail="No generated post found. Generate one first.")
    return payloads[-1]


@app.get("/health")
def health() -> dict[str, Any]:
    adapter = SpiderXHSAdapter()
    return {
        "ok": True,
        "generated_dir": str(GENERATED_DIR),
        "spider_xhs": adapter.status(),
    }


@app.get("/xhs/status")
def xhs_status() -> dict[str, Any]:
    return SpiderXHSAdapter().status()


@app.post("/workflow/generate")
def generate(body: GenerateBody) -> dict[str, Any]:
    result = create_workflow(
        WorkflowRequest(
            topic=body.topic,
            audience=body.audience,
            post_format=body.post_format,
            goal=body.goal,
        ),
        out_dir=GENERATED_DIR,
    )
    return result


@app.get("/workflow/latest")
def latest() -> dict[str, Any]:
    payload_path = latest_payload_path()
    payload = payload_path.read_text(encoding="utf-8")
    data = __import__("json").loads(payload)
    post_dir = payload_path.parent
    image_urls = [
        f"/generated/{post_dir.name}/images/{Path(path).name}"
        for path in data.get("images", [])
    ]
    return {
        "post_dir": str(post_dir),
        "payload_path": str(payload_path),
        "title": data.get("title", ""),
        "caption": data.get("caption", ""),
        "hashtags": data.get("hashtags", []),
        "image_paths": data.get("images", []),
        "image_urls": image_urls,
    }


@app.post("/xhs/search")
def search(body: SearchBody) -> dict[str, Any]:
    adapter = SpiderXHSAdapter()
    try:
        return adapter.search_notes(body.keyword, body.limit, body.cookies)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/xhs/publish")
def publish(body: PublishBody) -> dict[str, Any]:
    adapter = SpiderXHSAdapter()
    payload_path = Path(body.payload_path).expanduser() if body.payload_path else latest_payload_path()
    if not payload_path.exists():
        raise HTTPException(status_code=404, detail=f"payload not found: {payload_path}")
    if not body.dry_run and not body.confirm_publish:
        raise HTTPException(
            status_code=400,
            detail="confirm_publish=true is required before publishing to Xiaohongshu.",
        )
    try:
        return adapter.publish_from_payload(payload_path, body.cookies, dry_run=body.dry_run)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
