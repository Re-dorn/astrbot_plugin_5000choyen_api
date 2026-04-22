import asyncio
import io
import json
import urllib.error
import urllib.request

import astrbot.core.message.components as Comp
from astrbot import logger
from astrbot.api.event import filter
from astrbot.api.star import Context, Star
from astrbot.core import AstrBotConfig
from astrbot.core.platform import AstrMessageEvent
from PIL import Image as PILImage

try:
    from .fivek_api import build_request_url, parse_api_image_bytes, parse_text_payload
except ImportError:
    from fivek_api import build_request_url, parse_api_image_bytes, parse_text_payload


class FiveKApiPlugin(Star):
    GEN_CMDS = {"5k", "5000兆"}
    HELP_CMDS = {"5k-help", "5000兆帮助", "5k帮助"}
    RELOAD_CMDS = {"5k-reload", "5000兆重载", "5k重载"}

    def __init__(self, context: Context, config: AstrBotConfig):
        super().__init__(context)
        self.conf = config

    @filter.event_message_type(filter.EventMessageType.ALL)
    async def on_message(self, event: AstrMessageEvent):
        cmd, text = self._parse_command(event.get_message_str())
        if not cmd:
            return

        if cmd in self.HELP_CMDS:
            logger.info("[5k-api] command hit: help")
            async for result in self._handle_help(event):
                yield result
            return
        if cmd in self.RELOAD_CMDS:
            logger.info("[5k-api] command hit: reload")
            async for result in self._handle_reload(event):
                yield result
            return
        if cmd in self.GEN_CMDS:
            logger.info("[5k-api] command hit: generate")
            async for result in self._handle_generate(event, text):
                yield result
            return

    def _parse_command(self, raw: str) -> tuple[str, str]:
        text = (raw or "").strip()
        if not text:
            return "", ""

        if text[0] in ("/", "-"):
            text = text[1:].strip()
        if not text:
            return "", ""

        parts = text.split(None, 1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        return cmd, args

    async def _handle_generate(self, event: AstrMessageEvent, text: str):
        endpoint = str(self.conf.get("api_endpoint", "http://127.0.0.1:3000/api/5000choyen"))
        timeout = int(self.conf.get("request_timeout_sec", 12))
        default_top = str(self.conf.get("default_top", "5000兆"))
        default_bottom = str(self.conf.get("default_bottom", "我都要"))

        top, bottom = parse_text_payload(text, default_top, default_bottom)

        try:
            image_bytes = await asyncio.wait_for(
                asyncio.to_thread(self._fetch_image_bytes, endpoint, top, bottom, timeout),
                timeout=timeout + 2,
            )
        except asyncio.TimeoutError:
            yield event.plain_result("5k 生成超时，请稍后重试。")
            event.should_call_llm(True)
            event.stop_event()
            return
        except Exception as exc:
            yield event.plain_result(f"5k 生成失败：{exc}")
            event.should_call_llm(True)
            event.stop_event()
            return

        if self.conf.get("is_compress_image", True):
            max_px = int(self.conf.get("max_output_px", 1200))
            image_bytes = self._compress_image_if_needed(image_bytes, max_px)

        yield event.chain_result([Comp.Image.fromBytes(image_bytes)])
        event.should_call_llm(True)
        event.stop_event()

    async def _handle_help(self, event: AstrMessageEvent):
        endpoint = str(self.conf.get("api_endpoint", "http://127.0.0.1:3000/api/5000choyen"))
        help_text = (
            "5k 可用命令：\n"
            "- /5k 顶部 底部\n"
            "- /5k 顶部 | 底部（支持空格）\n"
            "- /5000兆 顶部 底部\n\n"
            f"当前 API: {endpoint}"
        )
        yield event.plain_result(help_text)
        event.should_call_llm(True)
        event.stop_event()

    async def _handle_reload(self, event: AstrMessageEvent):
        if not self._is_admin(event):
            yield event.plain_result("仅管理员可执行该命令。")
            event.should_call_llm(True)
            event.stop_event()
            return
        yield event.plain_result("5k-api 插件配置已重载（配置项即时生效）。")
        event.should_call_llm(True)
        event.stop_event()

    def _is_admin(self, event: AstrMessageEvent) -> bool:
        try:
            if hasattr(event, "is_admin") and event.is_admin():
                return True
        except Exception:
            pass
        admins = self.context.get_config().get("admins_id", [])
        return str(event.get_sender_id()) in {str(a) for a in admins}

    def _fetch_image_bytes(
        self, endpoint: str, top: str, bottom: str, timeout: int
    ) -> bytes:
        url = build_request_url(endpoint, top, bottom)
        req = urllib.request.Request(url, headers={"User-Agent": "astrbot-5000choyen-api/0.1"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = resp.read()
                content_type = (resp.headers.get("Content-Type") or "").lower()
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"API HTTP {exc.code}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"API 不可达: {exc.reason}") from exc

        if content_type.startswith("image/"):
            return body

        text = body.decode("utf-8", errors="ignore").strip()
        if text.startswith("{"):
            try:
                obj = json.loads(text)
                for key in ("data", "image", "base64", "b64"):
                    value = obj.get(key)
                    if isinstance(value, str) and value.strip():
                        text = value.strip()
                        break
            except json.JSONDecodeError:
                pass

        return parse_api_image_bytes(text)

    def _compress_image_if_needed(self, image: bytes, max_size: int) -> bytes:
        try:
            img = PILImage.open(io.BytesIO(image))
            if img.format == "GIF":
                return image
            if img.width <= max_size and img.height <= max_size:
                return image
            img.thumbnail((max_size, max_size), PILImage.Resampling.LANCZOS)
            buf = io.BytesIO()
            img.save(buf, format=img.format or "PNG")
            return buf.getvalue()
        except Exception:
            return image
