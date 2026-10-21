import sys
from pathlib import Path

for _candidate in Path(__file__).resolve().parents:
    if (_candidate / "shared").is_dir():
        sys.path.append(str(_candidate))
        break

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx

from app.core.config import settings
from shared.logging_config import configure_logging
from shared.middleware import RequestContextMiddleware

logger = configure_logging(settings.service_name, settings.log_level)

app = FastAPI(title="Insurance API Gateway", version="1.0.0")
app.add_middleware(RequestContextMiddleware, logger=logger)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ROUTES = (
    ("/api/auth", settings.auth_service_url),
    ("/api/claims", settings.claims_service_url),
    ("/api/notifications", settings.notification_service_url),
)
HOP_BY_HOP = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
    "host",
    "content-length",
}


def _target(path: str) -> str | None:
    for prefix, base in ROUTES:
        if path == prefix or path.startswith(prefix + "/"):
            return f"{base}{path}"
    return None


@app.get("/health")
async def health():
    statuses = {}
    async with httpx.AsyncClient(timeout=3.0) as client:
        for name, url in (
            ("auth", settings.auth_service_url),
            ("claims", settings.claims_service_url),
            ("notifications", settings.notification_service_url),
        ):
            try:
                response = await client.get(f"{url}/health")
                statuses[name] = response.json()
            except httpx.HTTPError:
                statuses[name] = {"status": "down"}
    overall = "ok" if all(item.get("status") == "ok" for item in statuses.values()) else "degraded"
    return {"status": overall, "service": settings.service_name, "dependencies": statuses}


@app.api_route("/{full_path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
async def proxy(full_path: str, request: Request):
    path = f"/{full_path}"
    destination = _target(path)
    if not destination:
        return JSONResponse({"detail": "Not found"}, status_code=404)

    headers = {key: value for key, value in request.headers.items() if key.lower() not in HOP_BY_HOP}
    request_id = getattr(request.state, "request_id", None)
    if request_id:
        headers["x-request-id"] = request_id
    body = await request.body()
    timeout = httpx.Timeout(30.0, connect=5.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            upstream = await client.request(
                request.method,
                destination,
                params=request.query_params,
                content=body if body else None,
                headers=headers,
            )
        except httpx.HTTPError:
            logger.error("Upstream request failed", extra={"path": path, "method": request.method})
            return JSONResponse({"detail": "Service unavailable"}, status_code=503)
    response_headers = {
        key: value for key, value in upstream.headers.items() if key.lower() not in HOP_BY_HOP
    }
    return Response(content=upstream.content, status_code=upstream.status_code, headers=response_headers)
