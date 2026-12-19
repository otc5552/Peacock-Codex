import ipaddress
import os
import secrets
from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from fastapi.middleware.cors import CORSMiddleware

from backend.runtime_api import router as runtime_router
from backend.agent_api import router as agent_router
from backend.memory_api import router as memory_router
from backend.model_api import router as model_router
from backend.project_api import router as project_router
from backend.file_api import router as file_router
from backend.media_api import router as media_router
from backend.search_api import router as search_router


app = FastAPI()


# Only the local dev frontends may call this API. Set
# PEACOCK_ALLOWED_ORIGINS="https://a.example,https://b.example" to widen it.
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "PEACOCK_ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,"
        "http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]

app.add_middleware(

    CORSMiddleware,

    allow_origins=ALLOWED_ORIGINS,

    allow_credentials=True,

    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],

    allow_headers=["Content-Type", "Authorization", "X-Peacock-Token"],
)


# ── Local-only guard ─────────────────────────────────────────────────────────
# The backend can read/write workspace files and call model providers, so it
# must not become a LAN service by accident. Without a token it only serves
# loopback clients with a loopback Host header (which also blocks DNS
# rebinding from a browser). Set PEACOCK_API_TOKEN to serve other clients;
# every request must then carry it as X-Peacock-Token or a Bearer token.
ALLOWED_HOSTS = {
    host.strip().lower()
    for host in os.environ.get(
        "PEACOCK_ALLOWED_HOSTS", "localhost,127.0.0.1,::1"
    ).split(",")
    if host.strip()
}


def _is_loopback(host):
    try:
        return ipaddress.ip_address(str(host or "")).is_loopback
    except ValueError:
        return str(host or "").lower() in {"localhost", "testclient"}


@app.middleware("http")
async def local_only_guard(request: Request, call_next):
    token = os.environ.get("PEACOCK_API_TOKEN", "").strip()
    if token:
        supplied = request.headers.get("x-peacock-token", "").strip()
        auth = request.headers.get("authorization", "").strip()
        if auth.lower().startswith("bearer "):
            supplied = supplied or auth[7:].strip()
        if not supplied or not secrets.compare_digest(supplied, token):
            return JSONResponse(status_code=401, content={"error": "unauthorized"})
        return await call_next(request)

    client_host = request.client.host if request.client else ""
    if not _is_loopback(client_host):
        return JSONResponse(
            status_code=403,
            content={"error": "backend is local-only; set PEACOCK_API_TOKEN for remote access"},
        )
    host_header = request.headers.get("host", "")
    hostname = (urlsplit(f"//{host_header}").hostname or "").lower()
    if hostname and hostname not in ALLOWED_HOSTS:
        return JSONResponse(status_code=403, content={"error": "host not allowed"})
    return await call_next(request)


app.include_router(runtime_router)
app.include_router(agent_router)
app.include_router(memory_router)
app.include_router(model_router)
app.include_router(project_router)
app.include_router(file_router)
app.include_router(media_router)
app.include_router(search_router)


@app.get("/")
def home():

    return {

        "message":

        "🔥 Peacock Codex Runtime Active"
    }
