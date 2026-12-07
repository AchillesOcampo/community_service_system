import json
from django.http import JsonResponse
from .forms import PublicRegistrationForm
from .models import CommunityService, ServiceRegistration


def registration_data(registration):
    return {
        "id": registration.id,
        "student_name": registration.student_name,
        "year_and_section": registration.year_and_section,
        "email": registration.email,
        "service__id": registration.service_id,
        "service__title": registration.service.title,
        "status": registration.status,
        "admin_comment": registration.admin_comment
    }


def api_registration_list(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Authentication required."},
            status=401
        )

    if request.method == "GET":
        registrations = ServiceRegistration.objects.select_related(
            "service"
        ).order_by("-submitted_at")
        data = [registration_data(item) for item in registrations]

        return JsonResponse(
            {"count": len(data), "registrations": data}
        )

    if request.method == "POST":
        try:
            data = json.loads(request.body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse(
                {"error": "Request body must contain valid JSON."},
                status=400
            )

        if not isinstance(data, dict):
            return JsonResponse(
                {"error": "JSON body must be an object."},
                status=400
            )

        service_id = data.get("service_id", data.get("service"))

        try:
            service_id = int(service_id)
        except (TypeError, ValueError):
            return JsonResponse(
                {"error": "A valid service_id is required."},
                status=400
            )

        try:
            service = CommunityService.objects.get(pk=service_id)
        except CommunityService.DoesNotExist:
            return JsonResponse(
                {"error": "The selected service does not exist."},
                status=400
            )

        form = PublicRegistrationForm(data)

        if not form.is_valid():
            return JsonResponse({"errors": form.errors}, status=400)

        registration = form.save(commit=False)
        registration.service = service
        registration.save()

        return JsonResponse(
            registration_data(registration),
            status=201
        )

    response = JsonResponse(
        {"error": "Method not allowed."},
        status=405
    )
    response["Allow"] = "GET, POST"
    return response
