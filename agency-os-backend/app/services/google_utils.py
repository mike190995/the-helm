import logging
import json
import os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from .secrets import get_secret

logger = logging.getLogger(__name__)

def get_workspace_service(api_name: str, api_version: str, scopes: list, subject: str = None):
    """
    Authenticates with Google Workspace APIs using Service Account credentials.
    Supports Domain-Wide Delegation if 'subject' is provided.
    """
    try:
        # 1. Try Standard File Path (Recommended for local/server)
        file_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        credentials = None
        
        if file_path and os.path.exists(file_path):
            credentials = service_account.Credentials.from_service_account_file(
                file_path, scopes=scopes
            )
        else:
            # 2. Try JSON String (Secret Manager)
            creds_json = get_secret("GOOGLE_APPLICATION_CREDENTIALS_JSON")
            if creds_json:
                creds_dict = json.loads(creds_json)
                credentials = service_account.Credentials.from_service_account_info(
                    creds_dict, scopes=scopes
                )
        
        if not credentials:
            logger.error("No valid credentials found.")
            return None

        # Apply Impersonation if requested
        if subject:
            credentials = credentials.with_subject(subject)

        return build(api_name, api_version, credentials=credentials)

    except Exception as e:
        logger.error(f"Failed to build {api_name} service: {e}")
        return None
