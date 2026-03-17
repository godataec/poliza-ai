from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.oidc import oauth
from app.core.security import create_access_token, decode_access_token, get_current_user
from app.schemas.user import UserResponse
from app.services import encryption as enc_svc
from app.services import user_service
from jose import JWTError

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.get("/login")
async def login(request: Request):
    """Inicia el flujo OIDC Authorization Code + PKCE redirigiendo a Azure AD."""
    redirect_uri = settings.OIDC_REDIRECT_URI
    return await oauth.azure.authorize_redirect(request, redirect_uri)


@router.get("/callback")
async def callback(request: Request, db: AsyncSession = Depends(get_db)):
    """Recibe el code de Azure AD, genera JWT interno y redirige al frontend."""
    try:
        token_response = await oauth.azure.authorize_access_token(request)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"OIDC error: {exc}")

    userinfo = token_response.get("userinfo") or {}
    id_token_claims = token_response.get("id_token_claims") or {}
    claims = {**id_token_claims, **userinfo}

    open_user_id = claims.get("oid") or claims.get("sub", "")
    email = claims.get("email") or claims.get("preferred_username", "")
    name = claims.get("name") or claims.get("given_name", "")
    last_name = claims.get("family_name")
    role = "VIEW_USER"

    user = await user_service.verify_and_save(db, open_user_id, email, name, last_name, role)

    jwt_payload = {
        "sub": str(user.id),
        "email": email,
        "name": name,
        "user": open_user_id,
        "roles": [user.role],
    }
    access_token = create_access_token(jwt_payload)
    redirect_url = f"{settings.FRONTEND_URL}/auth/callback?token={access_token}"
    return RedirectResponse(url=redirect_url)


@router.get("/me", response_model=UserResponse)
async def me(current_user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Retorna el perfil del usuario autenticado con PII desencriptada."""
    user = await user_service.get_by_open_user_id(db, current_user.open_user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserResponse(
        id=str(user.id),
        open_user_id=user.open_user_id,
        email=user.email,
        name=user.name,
        last_name=user.last_name,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
    )


@router.get("/validate")
async def validate(current_user=Depends(get_current_user)):
    """Verifica que el token JWT sea válido y retorna su payload."""
    return {
        "valid": True,
        "user_id": str(current_user.id),
        "role": current_user.role,
    }


@router.post("/logout")
async def logout():
    """Retorna la URL de cierre de sesión de Azure AD."""
    logout_url = (
        f"https://login.microsoftonline.com/{settings.AZURE_AD_TENANT_ID}/oauth2/v2.0/logout"
        f"?post_logout_redirect_uri={settings.OIDC_POST_LOGOUT_REDIRECT_URI}"
    )
    return {"logout_url": logout_url}
