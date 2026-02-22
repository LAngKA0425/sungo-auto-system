import logging

from google.cloud import vision

logger = logging.getLogger(__name__)


def detect_text(image_bytes: bytes) -> str:
    """Send image bytes to Google Cloud Vision and return detected text."""
    client = vision.ImageAnnotatorClient()
    image = vision.Image(content=image_bytes)

    response = client.text_detection(image=image)

    if response.error.message:
        raise RuntimeError(
            f"Vision API error: {response.error.message}"
        )

    annotations = response.text_annotations
    if not annotations:
        return "(No text detected in this image)"

    # First annotation contains the full concatenated text
    return annotations[0].description.strip()
