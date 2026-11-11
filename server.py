import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from heapq import nsmallest

class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    timeout = 5

    def reply(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/search":
            self.reply(404, {"error": "not found"})
            return
        params = parse_qs(url.query, keep_blank_values=True)
        queries = params.get("q", [])
        if set(params) != {"q"} or len(queries) != 1 or not 1 <= len(queries[0]) <= 64:
            self.reply(400, {"error": "expected one q, 1..64 characters"})
            return
        try:
            result = self.server.catalog.search(queries[0])
        except (OSError, ValueError, KeyError, TypeError):
            self.reply(500, {"error": "cannot read catalog"})
            return
        self.reply(200, result)


class Catalog:
    def __init__(self, path):
        self.path = path
        self.records = []
        self.lock = Lock()
        self.stats = None
        self.update()

    def load(self, path):
        with path.open(encoding="utf-8") as source:
            records = [json.loads(line) for line in source]
        return [(record, record['title'].lower()) for record in records]

    def update(self):
        stat = self.path.stat()
        stats = (stat.st_mtime_ns, stat.st_size)
        if stats != self.stats:
            records = self.load(self.path)
            self.records = records
            self.stats = stats

    def search(self, query):
        self.update()
        query = query.lower()
        matches = []
        for record, title in self.records:
            if query in title:
                matches.append(record)
        return {
            "total": len(matches),
            "items": nsmallest(10, matches, key=lambda score: (-score["score"], score["id"]))
        }


def main():
    parser = argparse.ArgumentParser(description="Single-threaded catalog search")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--data", type=Path, default=Path("data/catalog.jsonl"))
    args = parser.parse_args()
    if not args.data.is_file():
        parser.error(f"catalog does not exist: {args.data}")
    with HTTPServer((args.host, args.port), Handler) as server:
        server.catalog = Catalog(args.data)
        print(f"listening on http://{args.host}:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            raise KeyboardInterrupt("мяу")


if __name__ == "__main__":
    main()
