from __future__ import annotations

from rest_framework.response import Response


def success_response(message: str, data=None, meta: dict | None = None, status_code: int = 200) -> Response:
    return Response(
        {
            "success": True,
            "message": message,
            "data": data,
            "meta": meta,
        },
        status=status_code,
    )


def error_payload(message: str, details: list[str] | None = None) -> dict:
    payload = {"success": False, "message": message}
    if details:
        payload["details"] = details
    return payload
