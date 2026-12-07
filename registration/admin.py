from django.contrib import admin
from .models import CommunityService, ServiceRegistration


@admin.register(CommunityService)
class CommunityServiceAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "location",
        "event_date",
        "registration_deadline",
        "max_slots"
    )
    search_fields = ("title", "description", "location")
    list_filter = ("event_date", "registration_deadline")


@admin.register(ServiceRegistration)
class ServiceRegistrationAdmin(admin.ModelAdmin):
    list_display = (
        "student_name",
        "service",
        "year_and_section",
        "email",
        "status",
        "submitted_at"
    )
    search_fields = (
        "student_name",
        "year_and_section",
        "email",
        "service__title"
    )
    list_filter = ("status", "service")
