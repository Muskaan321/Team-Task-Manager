from __future__ import annotations

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

from apps.common.api import error_payload


def _flatten_validation(detail) -> list[str]:
    if isinstance(detail, dict):
        items: list[str] = []
        for key, value in detail.items():
            if isinstance(value, (list, tuple)):
                items.extend([f"{key}: {item}" for item in value])
            else:
                items.append(f"{key}: {value}")
        return items
    if isinstance(detail, (list, tuple)):
        return [str(item) for item in detail]
    return [str(detail)]


def custom_exception_handler(exc, context):
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(exc.messages)

    response = exception_handler(exc, context)
    if response is not None:
        details = _flatten_validation(response.data)
        message = "Validation error" if response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY else details[0] if details else "Request failed"
        response.data = error_payload(message, details)
        return response

    return Response(
        error_payload("An unexpected server error occurred."),
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
