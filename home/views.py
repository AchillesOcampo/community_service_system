from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from registration.forms import PublicRegistrationForm
from registration.models import CommunityService, ServiceRegistration


def service_catalog(request):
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
        "home/service_catalog.html",
        {"services": services}
    )


def service_detail(request, pk):
    service = get_object_or_404(CommunityService, pk=pk)

    if request.method == "POST":
        form = PublicRegistrationForm(request.POST)

        if form.is_valid():
            registration = form.save(commit=False)
            registration.service = service
            registration.save()
            messages.success(
                request,
                "Your request has been submitted successfully."
            )
            return redirect("service_detail", pk=service.pk)
    else:
        form = PublicRegistrationForm()

    accepted_students = ServiceRegistration.objects.filter(
        service=service,
        status="Accepted"
    ).order_by("student_name")

    return render(
        request,
        "home/service_detail.html",
        {
            "service": service,
            "form": form,
            "accepted_students": accepted_students
        }
    )
