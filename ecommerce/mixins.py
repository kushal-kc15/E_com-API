from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone

class MultiSerializerMixin:
    serializer_classes = {}

    def get_serializer_class(self):
        return self.serializer_classes.get(self.action, super().get_serializer_class())

class CacheResponseMixin:
    cache_timeout = 60 * 5

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        if request.method == 'GET' and response.status_code == 200:
            response['Cache-Control'] = f'max-age={self.cache_timeout}'
        else:
            response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        return response

class SoftDeleteMixin:

    def perform_destroy(self, instance):
        if hasattr(instance, 'deleted_at'):
            instance.deleted_at = timezone.now()
            instance.save()
        elif hasattr(instance, 'is_active'):
            instance.is_active = False
            instance.save()
        else:
            instance.delete()

class BulkCreateMixin:

    def create(self, request, *args, **kwargs):
        is_many = isinstance(request.data, list)
        serializer = self.get_serializer(data=request.data, many=is_many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

class ActionLogMixin:

    def perform_create(self, serializer):
        instance = serializer.save()
        self.log_action('create', instance)

    def perform_update(self, serializer):
        instance = serializer.save()
        self.log_action('update', instance)

    def perform_destroy(self, instance):
        self.log_action('delete', instance)
        instance.delete()

    def log_action(self, action, instance):
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f'User {self.request.user} performed {action} on {instance.__class__.__name__} (ID: {instance.pk})')

class OwnerQuerysetMixin:
    owner_field = 'user'

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.is_authenticated:
            return queryset.filter(**{self.owner_field: self.request.user})
        return queryset.none()

class NestedViewMixin:
    parent_lookup_field = 'pk'
    parent_lookup_url_kwarg = None
    parent_model = None
    parent_field = None

    def get_parent_object(self):
        lookup_url_kwarg = self.parent_lookup_url_kwarg or self.parent_lookup_field
        filter_kwargs = {self.parent_lookup_field: self.kwargs[lookup_url_kwarg]}
        return self.parent_model.objects.get(**filter_kwargs)

    def get_queryset(self):
        queryset = super().get_queryset()
        parent = self.get_parent_object()
        return queryset.filter(**{self.parent_field: parent})