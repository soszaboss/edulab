from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, HTTPException

from ....api.dependencies import get_current_superuser
from ....core.integrations.paytech import paytech_client
from ....core.logger import logging
from ....schemas.paytech.webhook import SMSCreate, SMSResponse

router = APIRouter(prefix="/sms", tags=["PayTech SMS"])
logger = logging.getLogger(__name__)


@router.post("/send", response_model=SMSResponse)
async def send_sms(
    sms_data: SMSCreate,
    current_user: Annotated[dict, Depends(get_current_superuser)],  # Superuser only
):
    """
    Envoyer un SMS via PayTech (admin uniquement).

    Seuls les superusers peuvent envoyer des SMS.

    Parameters
    ----------
    sms_data : SMSCreate
        Données du SMS (numéro et contenu)

    Returns
    -------
    SMSResponse
        Résultat de l'envoi
    """
    try:
        result = await paytech_client.send_sms(
            destination_number=sms_data.destination_number, sms_content=sms_data.sms_content
        )

        logger.info(f"SMS sent to {sms_data.destination_number} by admin {current_user['id']}")

        return SMSResponse(success=result.get("success", False), message=result.get("message", ""))

    except httpx.HTTPError as e:
        logger.error(f"PayTech SMS API error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"PayTech API error: {str(e)}")
