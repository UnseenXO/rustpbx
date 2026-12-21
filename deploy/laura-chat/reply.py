"""Loopback-only text reply service for RustPBX extension 1002."""

import json
import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import BoundedSemaphore

PROMPT_LIMIT = 4096
REPLY_LIMIT = 1400
SLOTS = BoundedSemaphore(4)


def text_reply(text):
    from mistralai.client import Mistral

    agent = os.environ.get("AGENT_NAME", "Laura")
    with Mistral(api_key=os.environ["MISTRAL_API_KEY"], timeout_ms=15000) as client:
        result = client.chat.complete(
            model=os.environ.get("LLM_MODEL", "mistral-small-latest"),
            messages=[
                {"role": "system", "content": f"You are {agent}, a concise text assistant. "
                 "You can answer questions but have no access to lab or voice tools in chat."},
                {"role": "user", "content": text},
            ],
            max_tokens=240,
        )
    content = result.choices[0].message.content
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Empty text completion")
    return content.strip().encode("utf-8")[:REPLY_LIMIT].decode("utf-8", errors="ignore").encode("utf-8")


class ChatHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/reply":
            self.send_error(404)
            return
        self.connection.settimeout(4)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 24576:
                raise ValueError("Invalid content length")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Expected an object")
            text = data.get("text")
            if not isinstance(text, str) or not text.strip() or len(text.encode("utf-8")) > PROMPT_LIMIT:
                raise ValueError("Invalid message")
        except (ValueError, OSError):
            self.send_error(400)
            return
        if not SLOTS.acquire(blocking=False):
            self.send_error(503)
            return
        try:
            body = text_reply(text)
        except Exception as error:
            logging.warning("Chat completion failed: %s", type(error).__name__)
            self.send_error(502)
            return
        finally:
            SLOTS.release()

        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 19092), ChatHandler) as server:
        server.serve_forever()
