import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.websocket.speech import router as speech_router
from app.core.config import settings

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.API_VERSION
)

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include WebSocket router
app.include_router(speech_router)

@app.get("/")
async def root():
    return {"message": f"{settings.PROJECT_NAME} is running"}
