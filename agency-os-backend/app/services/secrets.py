import os
import logging
from google.cloud import secretmanager
from google.api_core.exceptions import PermissionDenied, NotFound

logger = logging.getLogger(__name__)

def get_secret(secret_id: str, version_id: str = "latest", project_id: str = None) -> str:
    """
    Retrieves a secret from Google Secret Manager.
    Falls back to environment variables if not found or if running locally without Secret Manager access.
    """
    # 1. Try Environment Variable first (Local Dev / Override)
    env_value = os.getenv(secret_id)
    if env_value:
        return env_value

    # 2. Try Secret Manager
    if not project_id:
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
        
    if not project_id:
        # If we can't determine project ID, we can't access Secret Manager
        logger.warning(f"⚠️ Project ID not set. Cannot fetch secret '{secret_id}' from Secret Manager.")
        return None

    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/{project_id}/secrets/{secret_id}/versions/{version_id}"

    try:
        response = client.access_secret_version(request={"name": name})
        payload = response.payload.data.decode("UTF-8")
        logger.info(f"🔐 Successfully loaded secret: {secret_id}")
        return payload
    except (PermissionDenied, NotFound) as e:
        logger.warning(f"⚠️ Could not access secret '{secret_id}': {e}. Ensure it exists and permissions are correct.")
        return None
    except Exception as e:
        logger.error(f"❌ Error fetching secret '{secret_id}': {e}")
        return None
