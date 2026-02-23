"""
Custom exception handler for DRF.
"""
import logging
from django.conf import settings
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        return response
    # Log the real exception so we can fix it (visible in runserver console)
    logger.exception("Unhandled exception in API: %s", exc)
    if getattr(settings, 'DEBUG', False):
        return Response(
            {'detail': str(exc), 'type': type(exc).__name__},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    return Response(
        {'detail': 'A server error occurred. Please try again later.'},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR
    )
