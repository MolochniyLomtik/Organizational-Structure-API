from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_default_handler


class DomainError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Bad request."
    default_code = "bad_request"


class NotFoundError(DomainError):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "Resource not found."
    default_code = "not_found"


class ConflictError(DomainError):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Conflict."
    default_code = "conflict"


def api_exception_handler(exc, context):
    response = drf_default_handler(exc, context)
    if response is None:
        return None

    detail = response.data
    payload = {
        "error": {
            "code": getattr(exc, "default_code", "error"),
            "message": _first_message(detail),
            "details": detail if isinstance(detail, (dict, list)) else None,
        }
    }
    return Response(payload, status=response.status_code)


def _first_message(detail):
    if isinstance(detail, str):
        return detail
    if isinstance(detail, dict):
        for value in detail.values():
            if isinstance(value, list) and value:
                return str(value[0])
            if isinstance(value, str):
                return value
        return "Validation error."
    if isinstance(detail, list) and detail:
        return str(detail[0])
    return "Error."
