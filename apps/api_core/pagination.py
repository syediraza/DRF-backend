from django.core.paginator import InvalidPage
from rest_framework.exceptions import NotFound
from rest_framework.filters import OrderingFilter
from rest_framework.pagination import PageNumberPagination


class CountOptimizedPageNumberPagination(PageNumberPagination):
    """PageNumberPagination whose row count comes from a cheap ``view.get_count_queryset()``.

    List views that annotate their queryset with correlated subqueries (e.g. ``client_name`` /
    ``broker_name`` / ``client_affiliate_name``) expose a plain, un-annotated ``get_count_queryset()``
    so the COUNT is not run over that expensive annotated SQL.

    The count queryset is filtered by every filter backend EXCEPT ``OrderingFilter``. This matters:

      * Ordering never changes a row COUNT, so skipping it is semantically correct.
      * Applying the requested ordering to the plain count queryset raises
        ``FieldError: Cannot resolve keyword '<annotation>' into field`` whenever the ordering targets
        one of the list-only annotations — those columns do not exist on the un-annotated count
        queryset. (``queryset.order_by('client_name')`` resolves the field name eagerly, before the
        COUNT even runs.) Filtering/search backends still run, since they DO affect the count.

    Shared by every list endpoint that pairs an annotated list queryset with ``get_count_queryset``
    (Activity, Policy, Attachment) so the count/ordering logic lives in exactly one place.
    """

    page_size = 25
    page_size_query_param = "per_page"
    max_page_size = 100

    def paginate_queryset(self, queryset, request, view=None):
        page_size = self.get_page_size(request)
        if not page_size:
            return None

        self.request = request
        self.page_size = page_size

        paginator = self.django_paginator_class(queryset, page_size)

        if view is not None and hasattr(view, "get_count_queryset"):
            paginator.__dict__["count"] = self._filtered_count(view)

        page_number = self.get_page_number(request, paginator)

        try:
            self.page = paginator.page(page_number)
        except InvalidPage as exc:
            msg = self.invalid_page_message.format(page_number=page_number, message=str(exc))
            raise NotFound(msg) from exc

        if paginator.num_pages > 1 and self.template is not None:
            self.display_page_controls = True

        self.page_number = self.page.number
        return list(self.page)

    def _filtered_count(self, view):
        """Count the cheap ``get_count_queryset`` with filters/search applied but ordering skipped."""
        queryset = view.get_count_queryset()
        for backend in view.filter_backends:
            if issubclass(backend, OrderingFilter):
                continue
            queryset = backend().filter_queryset(view.request, queryset, view)
        return queryset.count()
