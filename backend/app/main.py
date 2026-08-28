"""Application factory.

Everything with a lifetime is built in the lifespan and torn down in the
`finally:` - most importantly the vault session store, whose teardown actually
locks each vault rather than merely forgetting the session key.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.database import engine
from app.errors import install_error_handlers
from app.logging import configure_logging
from app.routers import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging(settings.app_debug)
    app.state.addons = None
    app.state.vault_sessions = None
    try:
        yield
    finally:
        # Order matters: lock vaults before the process can exit.
        if app.state.vault_sessions is not None:
            await app.state.vault_sessions.close_all()
        await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(title="atelier", version="0.1.0", lifespan=lifespan)
    install_error_handlers(app)
    # A real prefix, not root_path: root_path only affects URL generation, so
    # the served path would differ between running directly and running behind
    # a proxy.  One path everywhere is worth the two extra characters.
    app.include_router(api_router, prefix=settings.api_prefix)
    return app


app = create_app()
