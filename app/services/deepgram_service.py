import logging
import websockets
from app.core.config import settings

logger = logging.getLogger(__name__)

async def get_deepgram_connection(
    model: str = "nova-2", 
    language: str = "en-US", 
    interim_results: bool = True
):
    """
    Establishes a WebSocket connection to Deepgram.
    """
    if not settings.DEEPGRAM_API_KEY:
        raise ValueError("DEEPGRAM_API_KEY is not set in environment")

    # Build params for Deepgram URL
    params = [
        f"model={model}",
        f"language={language}",
        f"interim_results={'true' if interim_results else 'false'}",
        "smart_format=true"
    ]
    
    if settings.DEEPGRAM_PROJECT_ID:
        params.append(f"tag={settings.DEEPGRAM_PROJECT_ID}")

    url = f"wss://api.deepgram.com/v1/listen?{'&'.join(params)}"
    headers = {"Authorization": f"Token {settings.DEEPGRAM_API_KEY}"}

    try:
        dg_connection = await websockets.connect(url, additional_headers=headers)
        logger.info(f"Connected to Deepgram: {url}")
        return dg_connection
    except Exception as e:
        logger.error(f"Failed to connect to Deepgram: {e}")
        raise
