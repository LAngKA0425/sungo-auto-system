import logging
import traceback

import httpx

from app.celery_app import celery
from app.config import TELEGRAM_BOT_TOKEN
from app.ocr import detect_text

logger = logging.getLogger(__name__)

TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"


@celery.task(bind=True, max_retries=2, default_retry_delay=5)
def process_telegram_photo(self, chat_id: int, file_id: str) -> None:
    """Download a Telegram photo, run OCR, and reply with the text."""
    try:
        logger.info(
            "Processing photo file_id=%s for chat_id=%s", file_id, chat_id
        )

        # 1. Resolve file path via Telegram Bot API
        resp = httpx.get(
            f"{TELEGRAM_API}/getFile",
            params={"file_id": file_id},
            timeout=30,
        )
        resp.raise_for_status()
        file_path = resp.json()["result"]["file_path"]

        # 2. Download the actual image bytes
        file_url = (
            f"https://api.telegram.org/file/bot{TELEGRAM_BOT_TOKEN}/{file_path}"
        )
        resp = httpx.get(file_url, timeout=60)
        resp.raise_for_status()
        image_bytes = resp.content
        logger.info(
            "Downloaded %d bytes for file_id=%s", len(image_bytes), file_id
        )

        # 3. Run Google Vision OCR
        text = detect_text(image_bytes)
        logger.info("OCR result (first 100 chars): %.100s", text)

        # 4. Send reply back to the Telegram chat
        reply_text = f"OCR Result:\n\n{text}"
        if len(reply_text) > 4096:
            reply_text = reply_text[:4093] + "..."

        resp = httpx.post(
            f"{TELEGRAM_API}/sendMessage",
            json={"chat_id": chat_id, "text": reply_text},
            timeout=30,
        )
        resp.raise_for_status()
        logger.info("Reply sent to chat_id=%s", chat_id)

    except Exception as exc:
        logger.error(
            "Task failed for chat_id=%s file_id=%s:\n%s",
            chat_id,
            file_id,
            traceback.format_exc(),
        )
        raise self.retry(exc=exc)
