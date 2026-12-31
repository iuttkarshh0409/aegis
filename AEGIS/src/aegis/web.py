"""Loopback only, read only AEGIS dashboard server."""
import argparse
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from . import briefing
from .projects import list_projects
from .tasks import list_tasks


ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "web" / "index.html"
DECISION_HEADING = re.compile(r"^## DEC-\d{4}-\d{2}-\d{2}-\d{3}\s+—\s+.+$")


def build_overview(root):
    root = Path(root)
    projects = list_projects(root)
    tasks = list_tasks(root)
    decision_text = (root / "data" / "decisions.md").read_text(encoding="utf-8")
    decisions = [line[3:].strip() for line in decision_text.splitlines() if DECISION_HEADING.match(line)]
    return {
        "date": date.today().isoformat(),
        "counts": {"projects": len(projects), "tasks": len(tasks), "decisions": len(decisions)},
        "projects": projects,
        "tasks": tasks,
        "decisions": decisions,
        "activity_available": False,
        "briefing": briefing.render(root),
        "sources": ["data/projects.json", "data/tasks.json", "data/decisions.md"],
    }


def handler_for(root):
    workspace = Path(root)

    class AegisHandler(BaseHTTPRequestHandler):
        server_version = "AEGISLocal/1.0"

        def _send(self, status, body, content_type):
            encoded = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", f"{content_type}; charset=utf-8")
            self.send_header("Content-Length", str(len(encoded)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(encoded)

        def do_GET(self):
            route = urlsplit(self.path).path
            if route == "/":
                try:
                    page = PAGE.read_text(encoding="utf-8")
                except OSError as error:
                    self._send(500, f"Dashboard page unavailable: {error}", "text/plain")
                    return
                self._send(200, page, "text/html")
            elif route == "/api/overview":
                try:
                    payload = json.dumps(build_overview(workspace), ensure_ascii=False)
                except (OSError, ValueError, json.JSONDecodeError) as error:
                    payload = json.dumps({"error": f"Could not read AEGIS records: {error}"})
                    self._send(500, payload, "application/json")
                    return
                self._send(200, payload, "application/json")
            elif route == "/favicon.svg":
                self._send(200, FAVICON, "image/svg+xml")
            else:
                page = ('<!doctype html><html lang="en"><meta charset="utf-8">'
                        '<meta name="viewport" content="width=device-width,initial-scale=1">'
                        '<title>Not found | AEGIS</title><body style="font-family:Manrope,sans-serif;'
                        'background:#131209;color:#f4f2e9;padding:48px">'
                        '<main><p>AEGIS local command centre</p><h1>This route is not available.</h1>'
                        '<a href="/" style="color:#d6ef82">Return to the dashboard</a></main></body></html>')
                self._send(404, page, "text/html")

        def log_message(self, fmt, *args):
            print("AEGIS local dashboard: " + (fmt % args))

    return AegisHandler


FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#131209"/><path d="M32 9 53 49H11L32 9Zm0 14-9 18h18L32 23Z" fill="#d6ef82" fill-rule="evenodd"/></svg>'


def serve(root=ROOT, port=8765):
    server = HTTPServer(("127.0.0.1", port), handler_for(root))
    print(f"AEGIS dashboard at http://127.0.0.1:{server.server_port} (loopback only). Press Ctrl+C to stop.")
    server.serve_forever()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run the read only AEGIS local dashboard")
    parser.add_argument("--root", type=Path, default=ROOT, help="AEGIS workspace folder")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args(argv)
    serve(args.root.resolve(), args.port)


if __name__ == "__main__":
    main()
