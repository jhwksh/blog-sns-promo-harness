"""웹 서버 (표준 라이브러리). 실행: python service/app.py  → http://localhost:8000
API  POST /api/start {url, text?}   GET /api/run/<id>   POST /api/decide/<id> {approve, reason}
환경변수  GEMINI_API_KEY (없으면 DEMO 모드), PORT
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import llm  # noqa: E402
import runner  # noqa: E402

STATIC = Path(__file__).resolve().parent / "static"


class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        b = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def _body(self):
        n = int(self.headers.get("Content-Length", 0))
        try:
            return json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return {}

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            return self._send(200, (STATIC / "index.html").read_bytes(), "text/html; charset=utf-8")
        if self.path == "/api/info":
            return self._send(200, {"mode": llm.mode(), "model": llm.MODEL})
        if self.path.startswith("/api/run/"):
            run = runner.RUNS.get(self.path.rsplit("/", 1)[1])
            return self._send(200, run) if run else self._send(404, {"error": "없는 실행"})
        self._send(404, {"error": "없음"})

    def do_POST(self):
        b = self._body()
        if self.path == "/api/start":
            url = str(b.get("url", "")).strip()
            if not url and not b.get("text"):
                return self._send(400, {"error": "블로그 주소를 입력하세요"})
            return self._send(200, {"id": runner.new_run(url, b.get("text", ""))["id"]})
        if self.path == "/api/baseline":
            try:
                return self._send(200, runner.baseline(str(b.get("url", "")).strip(), b.get("text", "")))
            except Exception as e:  # noqa: BLE001
                return self._send(500, {"error": str(e)})
        if self.path.startswith("/api/decide/"):
            ok = runner.decide(self.path.rsplit("/", 1)[1], bool(b.get("approve")), str(b.get("reason", ""))[:300])
            return self._send(200 if ok else 409, {"ok": ok})
        self._send(404, {"error": "없음"})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"http://localhost:{port}  모드={llm.mode()}")
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
