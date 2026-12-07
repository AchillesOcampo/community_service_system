from django.urls import path
from . import views


urlpatterns = [
    path("", views.admin_dashboard, name="admin_dashboard"),
    path(
        "requests/<int:pk>/review/",
        views.request_review,
        name="request_review"
    ),
    path(
        "requests/<int:pk>/delete/",
        views.request_delete,
        name="request_delete"
    ),
    path("events/", views.event_list, name="event_list"),
    path("events/create/", views.event_create, name="event_create"),
    path(
        "events/<int:pk>/edit/",
        views.event_update,
        name="event_update"
    ),
    path(
        "events/<int:pk>/view/",
        views.event_detail_admin,
        name="event_detail_admin"
    ),
    path(
        "events/<int:pk>/delete/",
        views.event_delete,
        name="event_delete"
    ),
]
