import logging

from fastapi import FastAPI, Request, Response

from app.tasks import process_telegram_photo

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Sungo Auto System")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/telegram/webhook")
async def telegram_webhook(request: Request):
    """Receive Telegram webhook updates and enqueue photo OCR tasks."""
    try:
        data = await request.json()
    except Exception:
        logger.exception("Failed to parse webhook JSON body")
        return Response(status_code=400, content="Bad request")

    logger.info("Received update_id=%s", data.get("update_id"))

    message = data.get("message")
    if not message:
        # Edited messages, channel posts, etc. — ignore
        logger.info("Update has no 'message' field, skipping")
        return {"ok": True}

    chat_id = message["chat"]["id"]
    photos = message.get("photo")

    if not photos:
        logger.info("No photos in message from chat_id=%s, skipping", chat_id)
        return {"ok": True}

    # Telegram sends photos as an array sorted by size — last element = highest resolution
    best_photo = photos[-1]
    file_id = best_photo["file_id"]

    logger.info("Enqueuing OCR task: chat_id=%s file_id=%s", chat_id, file_id)

    try:
        task = process_telegram_photo.delay(chat_id, file_id)
        logger.info("Task enqueued successfully: task_id=%s", task.id)
    except Exception:
        logger.exception("Failed to enqueue OCR task for chat_id=%s", chat_id)
        # Return 500 so Telegram will retry the update
        return Response(status_code=500, content="Enqueue failed")

    return {"ok": True}
