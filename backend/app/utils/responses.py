def success_response(message: str, data=None, meta: dict | None = None) -> dict:
    return {"success": True, "message": message, "data": data, "meta": meta}


def error_response(message: str, details: list[str] | None = None) -> dict:
    payload = {"success": False, "message": message}
    if details:
        payload["details"] = details
    return payload
