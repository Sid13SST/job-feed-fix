"""GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first. Standard library only (WSGI)."""
import json
from urllib.parse import parse_qs
from .feed import load, search

def app(environ, start_response):
    if environ.get("PATH_INFO", "").rstrip("/") != "/jobs":
        return _send(start_response, "404 Not Found", {"error": "not found"})
    if environ.get("REQUEST_METHOD", "GET") != "GET":
        return _send(start_response, "405 Method Not Allowed", {"error": "GET only"})
    qs = parse_qs(environ.get("QUERY_STRING", ""))
    one = lambda k: (qs.get(k) or [None])[0]
    fresher = (one("fresher_only") or "true").lower() not in ("0", "false", "no")
    jobs = search(load(), city=one("city"), role_contains=one("q"), fresher_only=fresher)
    return _send(start_response, "200 OK", jobs)

def _send(start_response, status, payload):
    body = json.dumps(payload).encode()
    start_response(status, [("Content-Type", "application/json"), ("Content-Length", str(len(body)))])
    return [body]

if __name__ == "__main__":
    from wsgiref.simple_server import make_server
    print("http://127.0.0.1:8000/jobs?city=Pune&q=analyst")
    make_server("", 8000, app).serve_forever()
