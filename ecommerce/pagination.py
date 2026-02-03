from rest_framework.pagination import PageNumberPagination, CursorPagination, LimitOffsetPagination
from rest_framework.response import Response

class StandardResultsPagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = 'page_size'
    max_page_size = 100

    def get_paginated_response(self, data):
        return Response({'pagination': {'count': self.page.paginator.count, 'total_pages': self.page.paginator.num_pages, 'current_page': self.page.number, 'next': self.get_next_link(), 'previous': self.get_previous_link(), 'page_size': self.page_size}, 'results': data})

class LargeResultsPagination(PageNumberPagination):
    page_size = 50
    page_size_query_param = 'page_size'
    max_page_size = 200

class SmallResultsPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 20

class ProductCursorPagination(CursorPagination):
    page_size = 20
    ordering = '-created_at'
    cursor_query_param = 'cursor'

class FlexiblePagination(LimitOffsetPagination):
    default_limit = 12
    max_limit = 100

    def get_paginated_response(self, data):
        return Response({'pagination': {'count': self.count, 'limit': self.limit, 'offset': self.offset, 'next': self.get_next_link(), 'previous': self.get_previous_link()}, 'results': data})