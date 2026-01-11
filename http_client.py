"""
Minimal HTTP client wrapper.
Uses requests when available, otherwise falls back to urllib.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

try:
    import requests as _requests
except Exception:
    _requests = None


class HTTPError(Exception):
    pass


class Response:
    def __init__(self, status_code: int, text: str, headers: Any):
        self.status_code = status_code
        self.text = text
        self.headers = headers

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise HTTPError(f"HTTP {self.status_code}")

    def json(self) -> Any:
        import json

        return json.loads(self.text)


def post(
    url: str,
    data: Optional[Dict[str, Any]] = None,
    timeout: Optional[float] = None,
    headers: Optional[Dict[str, str]] = None,
) -> Any:
    if _requests is not None:
        return _requests.post(url, data=data, timeout=timeout, headers=headers)

    from urllib import request as _request
    from urllib import parse as _parse
    from urllib import error as _error

    encoded = None
    if data is not None:
        if isinstance(data, dict):
            encoded = _parse.urlencode(data).encode("utf-8")
        elif isinstance(data, str):
            encoded = data.encode("utf-8")
        else:
            encoded = data

    req = _request.Request(url, data=encoded, headers=headers or {}, method="POST")
    try:
        with _request.urlopen(req, timeout=timeout) as resp:
            text = resp.read().decode("utf-8")
            return Response(resp.status, text, resp.headers)
    except _error.HTTPError as e:
        body = ""
        if e.fp is not None:
            body = e.fp.read().decode("utf-8", errors="replace")
        return Response(e.code, body, e.headers)
