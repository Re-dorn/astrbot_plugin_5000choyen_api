from __future__ import annotations

import base64
import binascii
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


def parse_text_payload(raw: str, default_top: str, default_bottom: str) -> tuple[str, str]:
    text = (raw or "").strip()
    if not text:
        return default_top, default_bottom

    normalized = text.replace("｜", "|")
    if "|" in normalized:
        top, bottom = normalized.split("|", 1)
        top = top.strip() or default_top
        bottom = bottom.strip() or default_bottom
        return top, bottom

    parts = text.split()
    if len(parts) == 1:
        return parts[0], default_bottom
    return parts[0], " ".join(parts[1:])


def build_request_url(endpoint: str, top: str, bottom: str) -> str:
    split = urlsplit(endpoint)
    query = dict(parse_qsl(split.query, keep_blank_values=True))
    query["top"] = top
    query["bottom"] = bottom
    return urlunsplit(
        (split.scheme, split.netloc, split.path, urlencode(query, doseq=True), split.fragment)
    )


def parse_api_image_bytes(response_text: str) -> bytes:
    raw = (response_text or "").strip()
    if not raw:
        raise ValueError("API 返回为空")

    if raw.startswith("data:image") and "," in raw:
        raw = raw.split(",", 1)[1].strip()

    try:
        return base64.b64decode(raw, validate=True)
    except binascii.Error as exc:
        raise ValueError("API 返回内容不是有效的 base64 图片") from exc
