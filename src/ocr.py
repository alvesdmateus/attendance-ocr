import base64
import json
import re
from pathlib import Path

import anthropic
from PIL import Image


_SYSTEM = """You are an attendance-sheet OCR assistant.
The user will send you an image of a paper attendance list.
The sheet has a grid layout:
  - Row 0 (headers): Day, ClassTopic, <StudentName>, <StudentName>, ...
  - Rows 1+: a class session per row with handwritten marks per student.
    "o" means PRESENT, "x" (or blank) means ABSENT.

Return ONLY a JSON object — no prose, no markdown fences — in this exact shape:
{
  "students": ["Name1", "Name2", ...],
  "sessions": [
    {
      "day": "Monday",
      "topic": "Verb to be",
      "marks": {"Name1": "present", "Name2": "absent", ...}
    }
  ]
}

Rules:
- "o" or "O" → "present"
- "x", "X", blank, or illegible → "absent"
- Preserve student names exactly as printed.
- If a cell is ambiguous lean toward "absent".
"""


def _encode_image(image_path: str) -> tuple[str, str]:
    """Return (base64_data, media_type) for the given image file."""
    path = Path(image_path)
    ext = path.suffix.lower()
    media_type_map = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    media_type = media_type_map.get(ext, "image/jpeg")

    # Open with Pillow to validate, then re-read raw bytes for base64
    Image.open(path).verify()
    raw = path.read_bytes()
    return base64.standard_b64encode(raw).decode("utf-8"), media_type


def extract_attendance(image_path: str) -> dict:
    """
    Send an attendance-sheet image to Claude Vision and return a dict with shape:
      {"students": [...], "sessions": [{day, topic, marks}, ...]}
    """
    image_data, media_type = _encode_image(image_path)

    client = anthropic.Anthropic()
    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=4096,
        system=_SYSTEM,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_data,
                        },
                    },
                    {
                        "type": "text",
                        "text": "Extract the attendance data from this sheet.",
                    },
                ],
            }
        ],
    )

    raw_text = next(
        block.text for block in response.content if block.type == "text"
    )

    # Strip accidental markdown fences
    raw_text = re.sub(r"```(?:json)?\s*", "", raw_text).strip()

    return json.loads(raw_text)
