from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Agency OS Backend"
    
    # Google Cloud
    PROJECT_ID: str = "agency-os-prod"
    LOCATION: str = "us-central1"
    
    # Cloud Tasks
    QUEUE_NAME: str = "whatsapp-process-queue"
    SERVICE_URL: str = "https://agency-os-backend-xyz.a.run.app" # Placeholder
    
    # WhatsApp
    WEBHOOK_VERIFY_TOKEN: str = "my_secret_token"
    WHATSAPP_API_TOKEN: str = ""
    WHATSAPP_PHONE_NUMBER_ID: str = ""
    
    # Vertex AI
    VERTEX_REGION: str = "us-central1"

    class Config:
        env_file = ".env"

settings = Settings()
