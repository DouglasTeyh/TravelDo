import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")
GROUPS_FILE = os.path.join(BASE_DIR, "groups.json")


class ChecklistHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def _read_json(self, path):
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        return "null"

    def _write_json(self, path, raw):
        data = json.loads(raw)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def do_GET(self):
        if self.path == "/api/items":
            payload = self._read_json(DATA_FILE)
        elif self.path == "/api/groups":
            payload = self._read_json(GROUPS_FILE)
        else:
            return super().do_GET()

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload.encode("utf-8"))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        if self.path == "/api/items":
            self._write_json(DATA_FILE, raw)
        elif self.path == "/api/groups":
            self._write_json(GROUPS_FILE, raw)
        else:
            return self.send_error(404)

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(b'{"ok":true}')


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8765), ChecklistHandler)
    print("Serving TravelDo + Groups API on http://localhost:8765", flush=True)
    server.serve_forever()
