from django.urls import path
from . import views


urlpatterns = [
    path("", views.service_catalog, name="service_catalog"),
    path(
        "service/<int:pk>/",
        views.service_detail,
        name="service_detail"
    ),
]
