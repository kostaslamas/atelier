"""Liveness, and one number that must never be invisible.

`vaults_unlocked` is published on purpose.  An unlocked vault is the app's most
dangerous state; if it is happening, it has to be visible without opening a
debugger.
"""

from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/health", tags=["system"])
async def health(request: Request) -> dict[str, object]:
    sessions = getattr(request.app.state, "vault_sessions", None)
    addons = getattr(request.app.state, "addons", None)
    return {
        "status": "ok",
        "vaults_unlocked": len(sessions) if sessions is not None else 0,
        "addons_loaded": len(addons) if addons is not None else 0,
        "addons_rejected": len(getattr(addons, "rejected", ())) if addons is not None else 0,
    }
