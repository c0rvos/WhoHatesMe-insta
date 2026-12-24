from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.concurrency import run_in_threadpool
from app.models import UnfollowRequest, AnalysisResponse, ExceptionRequest, UnfollowResponse
from app.services.instagram_service import instagram_service
from typing import List

router = APIRouter(prefix="/api/followers", tags=["followers"])


@router.get("/analyze/{username}", response_model=AnalysisResponse)
async def analyze_followers(username: str):
    """
    Analyser les followers et following

    - **username**: Nom d'utilisateur Instagram
    """
    try:
        result = await run_in_threadpool(
            instagram_service.analyze_followers, username
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/unfollow/{username}", response_model=UnfollowResponse)
async def unfollow_users(username: str, data: UnfollowRequest, background_tasks: BackgroundTasks):
    """
    Désabonner des utilisateurs (tâche en arrière-plan)

    - **username**: Nom d'utilisateur Instagram
    - **user_pks**: Liste des IDs des utilisateurs à désabonner
    """
    try:
        # Exécution en arrière-plan pour ne pas bloquer la requête HTTP.
        background_tasks.add_task(
            instagram_service.unfollow_users,
            username,
            data.user_pks,
        )
        return {
            "message": "Tâche de désabonnement démarrée",
            "total": len(data.user_pks),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/exceptions", response_model=List[str])
async def get_exceptions():
    """Obtenir tous les comptes protégés"""
    return instagram_service.get_exceptions()


@router.post("/exceptions/add")
async def add_exception(data: ExceptionRequest):
    """
    Ajouter un compte à la liste de protection

    - **username**: Nom d'utilisateur à protéger
    """
    instagram_service.add_exception(data.username)
    return {"message": f"@{data.username} ajouté à la liste de protection"}


@router.post("/exceptions/remove")
async def remove_exception(data: ExceptionRequest):
    """
    Retirer un compte de la liste de protection

    - **username**: Nom d'utilisateur à retirer
    """
    instagram_service.remove_exception(data.username)
    return {"message": f"@{data.username} retiré de la liste de protection"}
