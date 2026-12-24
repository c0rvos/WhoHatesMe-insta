from fastapi import APIRouter, HTTPException
from fastapi.concurrency import run_in_threadpool
from app.models import LoginRequest, TwoFARequest, LoginResponse, SessionLoginRequest
from app.services.instagram_service import instagram_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
async def login(data: LoginRequest):
    """
    Connexion à Instagram

    - **username**: Nom d'utilisateur Instagram
    - **password**: Mot de passe Instagram
    """
    try:
        # Le service est synchrone (instagrapi est bloquant) : on l'exécute
        # dans le pool de threads de FastAPI pour ne pas bloquer la boucle d'événements.
        result = await run_in_threadpool(
            instagram_service.login, data.username, data.password
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.post("/login-session", response_model=LoginResponse)
async def login_session(data: SessionLoginRequest):
    """
    Connexion via le cookie sessionid — alternative fiable quand le login
    par mot de passe est bloqué par Instagram (« version obsolète »).

    - **username**: Nom d'utilisateur (optionnel, déduit du sessionid)
    - **sessionid**: Valeur du cookie sessionid (F12 → Application → Cookies → instagram.com)
    """
    try:
        result = await run_in_threadpool(
            instagram_service.login_with_sessionid, data.username or "", data.sessionid
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.post("/verify-2fa", response_model=LoginResponse)
async def verify_2fa(data: TwoFARequest):
    """
    Vérifier le code 2FA

    - **username**: Nom d'utilisateur Instagram
    - **password**: Mot de passe Instagram
    - **code**: Code 2FA à 6 chiffres
    """
    try:
        result = await run_in_threadpool(
            instagram_service.verify_2fa,
            data.username,
            data.password,
            data.code,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))
