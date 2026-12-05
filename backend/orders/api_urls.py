from django.urls import path

from .api import (
    OrderListCreateView,
    OrderDetailView,
    OrderCancelView,
)

urlpatterns = [
    path("", OrderListCreateView.as_view(), name="api_order_list"),
    path("<int:pk>/", OrderDetailView.as_view(), name="api_order_detail"),
    path(
        "<int:pk>/cancel/",
        OrderCancelView.as_view(),
        name="api_order_cancel"
    ),
]