"""Local development HTTP server for the API Lambda.

Translates plain HTTP requests into API Gateway HTTP API (payload 2.0) events and calls
the real Lambda handler, so local behaviour matches deployed behaviour.

Local identity: instead of a JWT authorizer, the optional `X-Dev-User` and `X-Dev-Roles`
headers are placed into `requestContext.authorizer.jwt.claims` - the same shape the
API Gateway JWT authorizer produces. This file lives outside `src/` and is never deployed;
it also refuses to start unless FUNDRIVE_ENV=local.

Usage:  uv run python -m devtools.local_server [--port 8000]
"""

import argparse
import json
import os
import sys
import time
import uuid
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qsl, urlsplit

LOCAL_HOST = "127.0.0.1"
DEFAULT_DEV_USER = "dev.rep@example.test"
DEFAULT_DEV_ROLES = "fundrive-rep"


@dataclass
class FakeLambdaContext:
    function_name: str = "fundrive-api-local"
    function_version: str = "$LATEST"
    invoked_function_arn: str = "arn:aws:lambda:local:000000000000:function:fundrive-api-local"
    memory_limit_in_mb: int = 512
    aws_request_id: str = ""
    log_group_name: str = "local"
    log_stream_name: str = "local"

    def get_remaining_time_in_millis(self) -> int:
        return 30_000


def build_event(method: str, raw_path: str, headers: dict[str, str], body: bytes) -> dict[str, Any]:
    parts = urlsplit(raw_path)
    lower_headers = {k.lower(): v for k, v in headers.items()}
    request_id = str(uuid.uuid4())
    claims = {
        "sub": lower_headers.get("x-dev-user", DEFAULT_DEV_USER),
        "email": lower_headers.get("x-dev-user", DEFAULT_DEV_USER),
        "cognito:groups": lower_headers.get("x-dev-roles", DEFAULT_DEV_ROLES),
    }
    return {
        "version": "2.0",
        "routeKey": "$default",
        "rawPath": parts.path,
        "rawQueryString": parts.query,
        "queryStringParameters": dict(parse_qsl(parts.query)) or None,
        "headers": lower_headers,
        "requestContext": {
            "accountId": "000000000000",
            "apiId": "local",
            "domainName": "localhost",
            "requestId": request_id,
            "stage": "$default",
            "time": time.strftime("%d/%b/%Y:%H:%M:%S +0000", time.gmtime()),
            "timeEpoch": int(time.time() * 1000),
            "http": {
                "method": method,
                "path": parts.path,
                "protocol": "HTTP/1.1",
                "sourceIp": LOCAL_HOST,
                "userAgent": lower_headers.get("user-agent", ""),
            },
            "authorizer": {"jwt": {"claims": claims, "scopes": None}},
        },
        "body": body.decode("utf-8") if body else None,
        "isBase64Encoded": False,
    }


class _Handler(BaseHTTPRequestHandler):
    def _dispatch(self) -> None:
        # Imported lazily so the FUNDRIVE_ENV guard in main() runs before settings load.
        from fundrive.entrypoints.api import handler

        length = int(self.headers.get("content-length") or 0)
        body = self.rfile.read(length) if length else b""
        event = build_event(self.command, self.path, dict(self.headers.items()), body)
        context = FakeLambdaContext(aws_request_id=event["requestContext"]["requestId"])
        result = handler(event, context)  # type: ignore[arg-type]

        self.send_response(int(result.get("statusCode", 500)))
        for key, value in (result.get("headers") or {}).items():
            self.send_header(key, str(value))
        payload = (result.get("body") or "").encode("utf-8")
        self.send_header("content-length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    do_GET = _dispatch  # noqa: N815
    do_POST = _dispatch  # noqa: N815
    do_PUT = _dispatch  # noqa: N815
    do_PATCH = _dispatch  # noqa: N815
    do_DELETE = _dispatch  # noqa: N815


def main() -> int:
    parser = argparse.ArgumentParser(description="FUNDrive local API server (dev only)")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    env = os.environ.setdefault("FUNDRIVE_ENV", "local")
    if env != "local":
        print(json.dumps({"error": "local_server only runs with FUNDRIVE_ENV=local"}))
        return 1

    server = ThreadingHTTPServer((LOCAL_HOST, args.port), _Handler)
    print(f"FUNDrive local API on http://{LOCAL_HOST}:{args.port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
