import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from phases.p0_foundation.config import get_settings
from phases.p0_foundation.logging_config import configure_logging, request_id_var
from phases.p0_foundation.paths import PROJECT_ROOT
from phases.p5_api.v1.router import api_router


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "AI-powered restaurant recommendation API. "
            "End-user preferences are submitted via the web UI."
        ),
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def attach_request_id(request: Request, call_next):
        req_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        request_id_var.set(req_id)
        response = await call_next(request)
        response.headers["X-Request-ID"] = req_id
        return response

    app.include_router(api_router, prefix=settings.api_v1_prefix)

    # Serve the compiled React frontend if the dist folder is present.
    # In dev the Vite dev server runs separately; in production the Dockerfile
    # builds the frontend and copies dist/ into place.
    _dist = PROJECT_ROOT / "phases" / "p6_web_ui" / "dist"
    if _dist.exists():
        app.mount("/assets", StaticFiles(directory=_dist / "assets"), name="assets")

        @app.get("/{full_path:path}", include_in_schema=False)
        async def spa_fallback(full_path: str) -> FileResponse:
            return FileResponse(_dist / "index.html")
    else:
        @app.get("/", tags=["root"])
        async def root() -> dict:
            return {
                "message": "Zomato AI API — frontend not built yet",
                "docs": "/docs",
                "health": f"{settings.api_v1_prefix}/health",
            }

    return app


app = create_app()
