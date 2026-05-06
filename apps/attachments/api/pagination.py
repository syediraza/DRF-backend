from apps.api_core.pagination import CountOptimizedPageNumberPagination


class AttachmentPagination(CountOptimizedPageNumberPagination):
    """Attachment list pagination — see CountOptimizedPageNumberPagination.

    The count uses the view's get_count_queryset() and skips OrderingFilter, so ordering by any
    list-only annotation works instead of raising FieldError on the un-annotated count queryset.
    """
