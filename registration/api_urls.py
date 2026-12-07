from django.urls import path
from . import api_views


urlpatterns = [
    path(
        "registrations/",
        api_views.api_registration_list,
        name="api_registration_list"
    ),
]
