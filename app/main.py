import logging
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from app.auth import admin_auth_middleware
from app.database import init_db
from app.routers import admin_auth, enquiries, orders, gallery, announcements


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database tables on startup
    init_db()
    yield


app = FastAPI(title="Gift Management API", lifespan=lifespan)

# Registered before CORS so CORS remains the outermost middleware.
app.middleware("http")(admin_auth_middleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    # The site uses no cookies or auth headers; a wildcard origin must not carry credentials
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# TEMPORARY diagnostics: logs anything probing OpenAI-compatible endpoints
# (e.g. GET /v1/models) so the source client can be identified from its headers.
# Safe to remove once the probe source is known.
probe_logger = logging.getLogger("uvicorn.error")


@app.middleware("http")
async def log_unknown_api_probes(request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/v1/"):
        probe_logger.info(
            "Unknown API probe %s %s from %s | user-agent=%r referer=%r origin=%r",
            request.method,
            request.url.path,
            request.client.host if request.client else "-",
            request.headers.get("user-agent"),
            request.headers.get("referer"),
            request.headers.get("origin"),
        )
    return response

app.include_router(admin_auth.router)
app.include_router(enquiries.router)
app.include_router(orders.router)
app.include_router(gallery.router)
app.include_router(announcements.router)


# Admin console lives at /admin. These routes must be registered before the
# static mounts below, otherwise the "/" mount would swallow the request.
@app.get("/admin/login", include_in_schema=False)
def admin_login_page():
    return FileResponse("demo/admin-login.html")


@app.get("/admin", include_in_schema=False)
def admin_console():
    return FileResponse("demo/admin.html")


@app.get("/admin/", include_in_schema=False)
@app.get("/demo/admin.html", include_in_schema=False)
@app.get("/demo/admin", include_in_schema=False)
def admin_console_redirect():
    return RedirectResponse(url="/admin", status_code=301)


# HEAD is allowed too: uptime pingers (UptimeRobot, cron-job.org, etc.) often
# send HEAD, and a 404 makes them report failures and disable the keep-alive job.
@app.api_route("/health", methods=["GET", "HEAD"], include_in_schema=False)
def health_check():
    return {"status": "ok"}


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return FileResponse("frontend/assets/opulence-mark.png", media_type="image/png")


app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads"
)

app.mount(
    "/demo",
    StaticFiles(directory="demo", html=True),
    name="demo"
)

app.mount(
    "/",
    StaticFiles(directory="frontend", html=True),
    name="frontend"
)
