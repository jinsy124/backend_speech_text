import json
import logging
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.deepgram_service import get_deepgram_connection

logger = logging.getLogger(__name__)
router = APIRouter()

@router.websocket("/ws/speech")
async def websocket_speech(
    websocket: WebSocket,
    model: str = "nova-2",
    language: str = "en-US",
    interim_results: bool = True
):
    """
    WebSocket endpoint that bridges browser audio to Deepgram.
    """
    await websocket.accept()
    logger.info("Browser WebSocket accepted")

    try:
        dg_connection = await get_deepgram_connection(
            model=model, 
            language=language, 
            interim_results=interim_results
        )
        
        stop_event = asyncio.Event()

        async def receive_from_deepgram():
            """Continuously receives transcripts from Deepgram and sends to browser."""
            try:
                async for message in dg_connection:
                    if stop_event.is_set():
                        break
                    await websocket.send_text(message)
            except Exception as e:
                logger.error(f"Deepgram receive error: {e}")
            finally:
                stop_event.set()

        async def send_to_deepgram():
            """Continuously receives data from browser and sends to Deepgram."""
            chunk_count = 0
            try:
                while not stop_event.is_set():
                    try:
                        # Use receive() to handle both bytes and text if needed
                        message = await asyncio.wait_for(websocket.receive(), timeout=1.0)
                        
                        if "bytes" in message:
                            data = message["bytes"]
                            await dg_connection.send(data)
                            chunk_count += 1
                            if chunk_count % 100 == 0:
                                logger.info(f"Forwarded {chunk_count} audio chunks to Deepgram")
                                
                        elif "text" in message:
                            logger.info(f"Received text message from browser: {message['text']}")
                            # You could forward JSON config to Deepgram here if needed
                            
                    except asyncio.TimeoutError:
                        continue
            except WebSocketDisconnect:
                logger.info("Browser WebSocket disconnected")
            except Exception as e:
                logger.error(f"Error in send_to_deepgram: {e}")
            finally:
                stop_event.set()

        # Run both tasks concurrently
        await asyncio.gather(receive_from_deepgram(), send_to_deepgram())

    except Exception as e:
        logger.error(f"WebSocket bridge error: {e}")
    finally:
        # Cleanup
        try:
            await dg_connection.send(json.dumps({"type": "CloseStream"}))
            await dg_connection.close()
        except:
            pass
        
        if not websocket.client_state.name == "DISCONNECTED":
            await websocket.close()
        logger.info("WebSocket bridge session ended")
