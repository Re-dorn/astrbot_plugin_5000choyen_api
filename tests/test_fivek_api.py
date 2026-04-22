import base64
import sys
import unittest
from pathlib import Path


PLUGIN_DIR = Path(__file__).resolve().parents[1]
if str(PLUGIN_DIR) not in sys.path:
    sys.path.insert(0, str(PLUGIN_DIR))

from fivek_api import build_request_url, parse_api_image_bytes, parse_text_payload  # noqa: E402


class FiveKApiTests(unittest.TestCase):
    def test_parse_text_payload_pipe(self):
        top, bottom = parse_text_payload("谁来带我 | 上大分", "5000兆", "我都要")
        self.assertEqual(top, "谁来带我")
        self.assertEqual(bottom, "上大分")

    def test_parse_text_payload_space(self):
        top, bottom = parse_text_payload("狂澜 分割天地", "5000兆", "我都要")
        self.assertEqual(top, "狂澜")
        self.assertEqual(bottom, "分割天地")

    def test_parse_text_payload_single_or_empty(self):
        top, bottom = parse_text_payload("狂澜", "5000兆", "我都要")
        self.assertEqual(top, "狂澜")
        self.assertEqual(bottom, "我都要")
        t2, b2 = parse_text_payload("", "5000兆", "我都要")
        self.assertEqual((t2, b2), ("5000兆", "我都要"))

    def test_parse_api_image_bytes_data_url(self):
        payload = b"fake-image-bytes"
        b64 = base64.b64encode(payload).decode("ascii")
        data = parse_api_image_bytes(f"data:image/png;base64,{b64}")
        self.assertEqual(data, payload)

    def test_parse_api_image_bytes_plain_b64(self):
        payload = b"fake-image-bytes"
        b64 = base64.b64encode(payload).decode("ascii")
        data = parse_api_image_bytes(b64)
        self.assertEqual(data, payload)

    def test_build_request_url(self):
        url = build_request_url(
            "http://127.0.0.1:3000/api/5000choyen", "谁来带我", "上大分"
        )
        self.assertIn("top=%E8%B0%81%E6%9D%A5%E5%B8%A6%E6%88%91", url)
        self.assertIn("bottom=%E4%B8%8A%E5%A4%A7%E5%88%86", url)


if __name__ == "__main__":
    unittest.main()
