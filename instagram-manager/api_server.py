"""
Instagram Manager — Serveur API (FastAPI) + interface web statique.

Lance l'API et sert le frontend web (frontend/index.html).
C'est l'alternative web à l'application desktop (main.py).
"""

import os

from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.routes import auth, followers

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app = FastAPI(title="Instagram Manager API", version="1.0.0")
# L'API est personnelle et ne fournit pas de contrôle d'accès multi-utilisateur.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
app.include_router(auth.router)
app.include_router(followers.router)
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/", include_in_schema=False)
async def index():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok"}


def main():
    import uvicorn
    from config import get_settings

    uvicorn.run(app, host="127.0.0.1", port=get_settings().api_port)


if __name__ == "__main__":
    main()
