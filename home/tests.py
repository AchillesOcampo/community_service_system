from django.test import TestCase
from django.urls import reverse
from registration.models import CommunityService, ServiceRegistration


class ServicePortalTests(TestCase):
    def setUp(self):
        self.service = CommunityService.objects.create(
            title="Park Cleanup",
            description="Clean the neighborhood park.",
            requirements="Bring gloves.",
            priorities="All Year Levels",
            location="Community Park",
            event_date="December 20, 2026 at 8:00 AM",
            registration_deadline="December 15, 2026 at 5:00 PM",
            decision_deadline="December 17, 2026 at 5:00 PM",
            max_slots=30
        )

    def test_catalog_lists_services_and_accepted_capacity(self):
        ServiceRegistration.objects.create(
            service=self.service,
            student_name="Accepted Student",
            year_and_section="4A",
            email="accepted@example.com",
            status="Accepted"
        )

        response = self.client.get(reverse("service_catalog"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Park Cleanup")
        self.assertContains(response, "1 / 30")

    def test_public_registration_creates_pending_request(self):
        response = self.client.post(
            reverse("service_detail", args=[self.service.pk]),
            {
                "student_name": "New Student",
                "year_and_section": "2B",
                "email": "new@example.com"
            }
        )

        self.assertRedirects(
            response,
            reverse("service_detail", args=[self.service.pk])
        )
        registration = ServiceRegistration.objects.get()
        self.assertEqual(registration.status, "Pending")
        self.assertEqual(registration.service, self.service)

    def test_public_accepted_students_table_excludes_other_statuses(self):
        ServiceRegistration.objects.create(
            service=self.service,
            student_name="Public Student",
            year_and_section="3C",
            email="private@example.com",
            status="Accepted"
        )
        ServiceRegistration.objects.create(
            service=self.service,
            student_name="Private Pending Student",
            year_and_section="1A",
            email="pending@example.com",
            status="Pending"
        )

        response = self.client.get(
            reverse("service_detail", args=[self.service.pk])
        )

        self.assertContains(response, "Public Student")
        self.assertNotContains(response, "Private Pending Student")
        self.assertNotContains(response, "private@example.com")
        self.assertNotContains(response, "pending@example.com")

    def test_registration_stays_open_after_the_entered_deadline(self):
        self.service.registration_deadline = "January 1, 2000 at 8:00 AM"
        self.service.save()

        response = self.client.post(
            reverse("service_detail", args=[self.service.pk]),
            {
                "student_name": "Late Student",
                "year_and_section": "2B",
                "email": "late@example.com"
            }
        )

        self.assertRedirects(
            response,
            reverse("service_detail", args=[self.service.pk])
        )
        self.assertTrue(
            ServiceRegistration.objects.filter(
                student_name="Late Student",
                service=self.service
            ).exists()
        )
