import argparse
from http import HTTPStatus
import json
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer, make_server

from astrology import make_chart
from reading import build_reading


STATIC = Path(__file__).resolve().parent / "static"
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/reading.js": ("reading.js", "text/javascript; charset=utf-8"),
    "/visual.js": ("visual.js", "text/javascript; charset=utf-8"),
    "/fonts.css": ("fonts.css", "text/css; charset=utf-8"),
    "/thien-ban-logo.png": ("thien-ban-logo.png", "image/png"),
    "/thien-ban-tab-v2.png": ("thien-ban-tab-v2.png", "image/png"),
    "/favicon.ico": ("favicon.ico", "image/x-icon"),
    "/thien-ban-night.webp": ("thien-ban-night.webp", "image/webp"),
    "/thien-ban-night-mobile.webp": ("thien-ban-night-mobile.webp", "image/webp"),
}
for family, styles in (("inter", ("normal",)), ("playfair-display", ("normal", "italic"))):
    for subset in ("latin", "vietnamese"):
        for style in styles:
            font = f"{family}-{subset}-wght-{style}.woff2"
            ASSETS[f"/{font}"] = (font, "font/woff2")
JSON_TYPE = "application/json; charset=utf-8"
MAX_BODY = 4096


def response(start_response, status, payload, content_type=JSON_TYPE):
    if content_type == JSON_TYPE:
        payload = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    start_response(f"{status.value} {status.phrase}", [
        ("Content-Type", content_type),
        ("Content-Length", str(len(payload))),
        ("Cache-Control", "no-store"),
        ("X-Content-Type-Options", "nosniff"),
    ])
    return [payload]


def chart_request(environ, start_response):
    if environ.get("CONTENT_TYPE", "").split(";", 1)[0].strip().lower() != "application/json":
        return response(start_response, HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": "Hãy gửi dữ liệu JSON."})
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        length = 0
    if not 1 <= length <= MAX_BODY:
        return response(start_response, HTTPStatus.BAD_REQUEST, {"error": "Kích thước dữ liệu không hợp lệ."})
    try:
        body = json.loads(environ["wsgi.input"].read(length))
        chart = make_chart(body)
        if body.get("includeReading") is True:
            chart["reading"] = build_reading(chart)
    except (json.JSONDecodeError, UnicodeDecodeError, RecursionError):
        return response(start_response, HTTPStatus.BAD_REQUEST, {"error": "Dữ liệu JSON không hợp lệ."})
    except ValueError as error:
        return response(start_response, HTTPStatus.BAD_REQUEST, {"error": str(error)})
    return response(start_response, HTTPStatus.OK, chart)


def application(environ, start_response):
    method, path = environ["REQUEST_METHOD"], environ["PATH_INFO"]
    asset = ASSETS.get(path)
    if asset and method in ("GET", "HEAD"):
        filename, content_type = asset
        result = response(start_response, HTTPStatus.OK, (STATIC / filename).read_bytes(), content_type)
        return [] if method == "HEAD" else result
    if path == "/api/chart" and method == "POST":
        return chart_request(environ, start_response)
    result = response(start_response, HTTPStatus.NOT_FOUND, {"error": "Không tìm thấy đường dẫn."})
    return [] if method == "HEAD" else result


class DevelopmentServer(ThreadingMixIn, WSGIServer):
    daemon_threads = True


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--production", action="store_true")
    args = parser.parse_args()
    if args.production:
        from waitress import serve

        serve(application, host=args.host, port=args.port, max_request_body_size=MAX_BODY)
    else:
        with make_server(args.host, args.port, application, server_class=DevelopmentServer) as server:
            print(f"Thien Ban: http://{args.host}:{args.port}", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
