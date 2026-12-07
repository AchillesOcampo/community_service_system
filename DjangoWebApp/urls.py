
from django.contrib import admin
from django.conf import settings
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("home.urls")),
    path("", include(("home.urls", "home"), namespace="home")),
    path(
        'registration/',
        include('registration.urls')
    ),

    path(
        'api/',
        include('registration.api_urls')
    ),
    path(
        'accounts/',
        include('django.contrib.auth.urls')
    ),
]

if settings.DEBUG:
    import debug_toolbar
    urlpatterns += [
        path("__debug__/", include(debug_toolbar.urls)),
    ]
