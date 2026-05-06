from apps.api_core.pagination import CountOptimizedPageNumberPagination


class ActivityPagination(CountOptimizedPageNumberPagination):
    """Activity list pagination — see CountOptimizedPageNumberPagination.

    The count uses ActivityViewSet.get_count_queryset() (plain Activity.objects.all()) and skips
    OrderingFilter, so ordering by the list-only annotations broker_name / client_affiliate_name
    works instead of raising FieldError on the un-annotated count queryset.
    """
