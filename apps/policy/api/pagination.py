from apps.api_core.pagination import CountOptimizedPageNumberPagination


class PolicyPagination(CountOptimizedPageNumberPagination):
    """Policy list pagination — see CountOptimizedPageNumberPagination.

    The count uses PolicyViewSet.get_count_queryset() (plain Policy.objects.all()) and skips
    OrderingFilter, so ordering by the list-only annotations client_name / broker_name works
    (previously raised FieldError on the un-annotated count queryset).
    """
