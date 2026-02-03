from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.http import Http404
from django.core.exceptions import ValidationError

def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        if isinstance(exc, Http404):
            return Response({'error': 'Not found', 'message': str(exc), 'status_code': 404}, status=status.HTTP_404_NOT_FOUND)
        if isinstance(exc, ValidationError):
            return Response({'error': 'Validation error', 'message': exc.messages if hasattr(exc, 'messages') else str(exc), 'status_code': 400}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'error': 'Internal server error', 'message': 'An unexpected error occurred.', 'status_code': 500}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    custom_response_data = {'error': get_error_type(response.status_code), 'status_code': response.status_code}
    if isinstance(response.data, dict):
        if 'detail' in response.data:
            custom_response_data['message'] = response.data['detail']
        else:
            custom_response_data['details'] = response.data
    elif isinstance(response.data, list):
        custom_response_data['messages'] = response.data
    else:
        custom_response_data['message'] = str(response.data)
    response.data = custom_response_data
    return response

def get_error_type(status_code):
    error_types = {400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden', 404: 'Not Found', 405: 'Method Not Allowed', 406: 'Not Acceptable', 409: 'Conflict', 429: 'Too Many Requests', 500: 'Internal Server Error', 502: 'Bad Gateway', 503: 'Service Unavailable'}
    return error_types.get(status_code, 'Error')