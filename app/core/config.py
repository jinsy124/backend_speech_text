import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "Speech-to-Text Backend"
    API_VERSION: str = "1.0.0"
    
    DEEPGRAM_API_KEY: str = os.getenv("DEEPGRAM_API_KEY")
    DEEPGRAM_PROJECT_ID: str = os.getenv("DEEPGRAM_PROJECT_ID")

settings = Settings()
