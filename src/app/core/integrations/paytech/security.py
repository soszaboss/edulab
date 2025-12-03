"""PayTech webhook signature verification."""

import hashlib

from ...config import settings


def verify_webhook_signature(api_key_sha256: str, api_secret_sha256: str) -> bool:
    """
    Vérifier que le webhook vient bien de PayTech.

    PayTech envoie les clés hashées en SHA256. On compare avec nos clés hashées.

    Parameters
    ----------
    api_key_sha256 : str
        SHA256 hash of API key from webhook
    api_secret_sha256 : str
        SHA256 hash of API secret from webhook

    Returns
    -------
    bool
        True si les signatures correspondent
    """
    if not settings.PAYTECH_API_KEY or not settings.PAYTECH_API_SECRET:
        return False

    expected_key = hashlib.sha256(settings.PAYTECH_API_KEY.encode()).hexdigest()

    expected_secret = hashlib.sha256(settings.PAYTECH_API_SECRET.encode()).hexdigest()

    return api_key_sha256 == expected_key and api_secret_sha256 == expected_secret
