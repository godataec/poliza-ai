from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
import httpx

from app.core.config import settings
from app.core.database import get_db
from app.core.security import require_roles
from app.models.enums import UserRole
from app.services import user_service

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.post("/sync-azure-ad-users", status_code=status.HTTP_200_OK)
async def sync_azure_ad_users(
    _=require_roles(UserRole.SUPER_ADMIN.value),
    db: AsyncSession = Depends(get_db),
):
    """Sincroniza usuarios desde Azure AD (Microsoft Graph API)."""
    # Get access token for Microsoft Graph using client credentials
    token_url = (
        f"https://login.microsoftonline.com/{settings.AZURE_AD_TENANT_ID}/oauth2/v2.0/token"
    )
    async with httpx.AsyncClient() as client:
        token_resp = await client.post(
            token_url,
            data={
                "grant_type": "client_credentials",
                "client_id": settings.AZURE_AD_CLIENT_ID,
                "client_secret": settings.AZURE_AD_CLIENT_SECRET,
                "scope": "https://graph.microsoft.com/.default",
            },
        )
        if token_resp.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Failed to obtain Microsoft Graph token",
            )
        graph_token = token_resp.json().get("access_token")

        # Fetch users from Microsoft Graph
        users_resp = await client.get(
            "https://graph.microsoft.com/v1.0/users",
            headers={"Authorization": f"Bearer {graph_token}"},
            params={"$select": "id,displayName,givenName,surname,mail,userPrincipalName"},
        )
        if users_resp.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Failed to fetch users from Microsoft Graph",
            )

    ad_users = users_resp.json().get("value", [])
    synced = 0
    for ad_user in ad_users:
        open_user_id = ad_user.get("id", "")
        email = ad_user.get("mail") or ad_user.get("userPrincipalName", "")
        name = ad_user.get("givenName") or ad_user.get("displayName", "")
        last_name = ad_user.get("surname")
        if open_user_id and email:
            await user_service.verify_and_save(db, open_user_id, email, name, last_name)
            synced += 1

    return {"synced": synced, "total_from_ad": len(ad_users)}
