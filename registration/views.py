from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import CommunityServiceForm
from .models import CommunityService, ServiceRegistration


@login_required
def admin_dashboard(request):
    services = (
        CommunityService.objects
        .annotate(
            accepted_count=Count(
                "registrations",
                filter=Q(registrations__status="Accepted")
            )
        )
        .order_by("title")
    )

    return render(
        request,
        "registration/admin_dashboard.html",
        {
            "total_events": CommunityService.objects.count(),
            "pending_requests": ServiceRegistration.objects.filter(
                status="Pending"
            ).count(),
            "accepted_students": ServiceRegistration.objects.filter(
                status="Accepted"
            ).count(),
            "denied_requests": ServiceRegistration.objects.filter(
                status="Denied"
            ).count(),
            "services": services
        }
    )


@login_required
def request_review(request, pk):
    registration = get_object_or_404(ServiceRegistration, pk=pk)

    if request.method == "POST":
        registration.admin_comment = request.POST.get("admin_comment", "")
        action = request.POST.get("action")

        if action == "admit":
            registration.status = "Accepted"
            registration.save()
            messages.success(request, "Request admitted successfully.")
            return redirect("admin_dashboard")

        if action == "decline":
            registration.status = "Denied"
            registration.save()
            messages.success(request, "Request declined successfully.")
            return redirect("admin_dashboard")

    return render(
        request,
        "registration/request_review.html",
        {"registration": registration}
    )


@login_required
def request_delete(request, pk):
    registration = get_object_or_404(ServiceRegistration, pk=pk)

    if request.method == "POST":
        registration.delete()
        messages.success(request, "Registration deleted successfully.")
        return redirect("admin_dashboard")

    return render(
        request,
        "registration/request_confirm_delete.html",
        {"registration": registration}
    )


@login_required
def event_list(request):
    services = (
        CommunityService.objects
        .annotate(
            accepted_count=Count(
                "registrations",
                filter=Q(registrations__status="Accepted")
            )
        )
        .order_by("pk")
    )

    return render(
        request,
        "registration/event_list.html",
        {"services": services}
    )


@login_required
def event_create(request):
    if request.method == "POST":
        form = CommunityServiceForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Event created successfully.")
            return redirect("event_list")
    else:
        form = CommunityServiceForm()

    return render(
        request,
        "registration/event_form.html",
        {"form": form, "page_title": "Create Event"}
    )


@login_required
def event_update(request, pk):
    service = get_object_or_404(CommunityService, pk=pk)

    if request.method == "POST":
        form = CommunityServiceForm(request.POST, instance=service)

        if form.is_valid():
            form.save()
            messages.success(request, "Event updated successfully.")
            return redirect("event_list")
    else:
        form = CommunityServiceForm(instance=service)

    return render(
        request,
        "registration/event_form.html",
        {
            "form": form,
            "service": service,
            "page_title": "Edit Event"
        }
    )


@login_required
def event_detail_admin(request, pk):
    service = get_object_or_404(CommunityService, pk=pk)
    accepted_students = service.registrations.filter(
        status="Accepted"
    ).order_by("student_name")

    return render(
        request,
        "registration/event_accepted.html",
        {
            "service": service,
            "accepted_students": accepted_students
        }
    )


@login_required
def event_delete(request, pk):
    service = get_object_or_404(CommunityService, pk=pk)

    if request.method == "POST":
        service.delete()
        messages.success(request, "Event deleted successfully.")
        return redirect("event_list")

    return render(
        request,
        "registration/event_confirm_delete.html",
        {"service": service}
    )
