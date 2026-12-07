import json
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import CommunityService, ServiceRegistration


class RegistrationPortalTests(TestCase):
    def setUp(self):
        self.service = CommunityService.objects.create(
            title="Food Drive",
            description="Sort donations.",
            requirements="Bring a reusable water bottle.",
            priorities="All Year Levels",
            location="Student Center",
            event_date="December 20, 2026 at 8:00 AM",
            registration_deadline="December 15, 2026 at 5:00 PM",
            decision_deadline="December 17, 2026 at 5:00 PM"
        )
        self.registration = ServiceRegistration.objects.create(
            service=self.service,
            student_name="Request Student",
            year_and_section="4A",
            email="student@example.com"
        )

    def test_staff_views_require_login(self):
        protected_urls = [
            reverse("admin_dashboard"),
            reverse("request_review", args=[self.registration.pk]),
            reverse("request_delete", args=[self.registration.pk]),
            reverse("event_list"),
            reverse("event_create"),
            reverse("event_update", args=[self.service.pk]),
            reverse("event_detail_admin", args=[self.service.pk]),
            reverse("event_delete", args=[self.service.pk])
        ]

        for url in protected_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn("/accounts/login/", response.url)

    def test_registration_api_requires_authentication(self):
        response = self.client.get(reverse("api_registration_list"))

        self.assertEqual(response.status_code, 401)
        self.assertEqual(
            response.json(),
            {"error": "Authentication required."}
        )

    def test_staff_pages_render(self):
        user = get_user_model().objects.create_user(
            username="staff",
            password="test-password"
        )
        self.client.force_login(user)

        page_urls = [
            reverse("admin_dashboard"),
            reverse("request_review", args=[self.registration.pk]),
            reverse("request_delete", args=[self.registration.pk]),
            reverse("event_list"),
            reverse("event_create"),
            reverse("event_update", args=[self.service.pk]),
            reverse("event_detail_admin", args=[self.service.pk]),
            reverse("event_delete", args=[self.service.pk]),
            reverse("login")
        ]

        for url in page_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

        review_page = self.client.get(
            reverse("request_review", args=[self.registration.pk])
        )
        self.assertContains(review_page, "Year &amp; Section")
        self.assertContains(review_page, "Event Title")
        self.assertContains(review_page, "Current Status")
        self.assertContains(review_page, 'name="action" value="admit"')
        self.assertContains(review_page, 'name="action" value="decline"')
        self.assertContains(review_page, "Delete Request")

        event_form_response = self.client.get(reverse("event_create"))
        self.assertContains(
            event_form_response,
            'placeholder="e.g., December 10, 2026 at 8:00 AM"'
        )
        self.assertContains(
            event_form_response,
            "Decision of Accepting and Declining Request Deadline"
        )
        self.assertNotContains(event_form_response, "datetime-local")

    def test_event_admin_detail_lists_only_accepted_students(self):
        accepted_student = ServiceRegistration.objects.create(
            service=self.service,
            student_name="Accepted Student",
            year_and_section="3A",
            email="accepted@example.com",
            status="Accepted",
            admin_comment="Confirmed"
        )
        ServiceRegistration.objects.create(
            service=self.service,
            student_name="Denied Student",
            year_and_section="2B",
            email="denied@example.com",
            status="Denied"
        )
        user = get_user_model().objects.create_user(
            username="staff",
            password="test-password"
        )
        self.client.force_login(user)

        response = self.client.get(
            reverse("event_detail_admin", args=[self.service.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Food Drive")
        self.assertContains(response, "Student Center")
        self.assertContains(response, "Accepted Student")
        self.assertContains(response, "accepted@example.com")
        self.assertContains(response, "Confirmed")
        self.assertContains(
            response,
            reverse("request_delete", args=[accepted_student.pk])
        )
        self.assertNotContains(response, "Denied Student")
        self.assertNotContains(response, "denied@example.com")
        self.assertContains(response, "Back to Manage Events")

    def test_staff_can_review_and_delete_a_request(self):
        user = get_user_model().objects.create_user(
            username="staff",
            password="test-password"
        )
        self.client.force_login(user)

        decline_response = self.client.post(
            reverse("request_review", args=[self.registration.pk]),
            {
                "action": "decline",
                "admin_comment": "Please provide more details."
            }
        )

        self.assertRedirects(decline_response, reverse("admin_dashboard"))
        self.registration.refresh_from_db()
        self.assertEqual(self.registration.status, "Denied")
        self.assertEqual(
            self.registration.admin_comment,
            "Please provide more details."
        )

        admit_response = self.client.post(
            reverse("request_review", args=[self.registration.pk]),
            {"action": "admit", "admin_comment": "Approved"}
        )

        self.assertRedirects(admit_response, reverse("admin_dashboard"))
        self.registration.refresh_from_db()
        self.assertEqual(self.registration.status, "Accepted")
        self.assertEqual(self.registration.admin_comment, "Approved")

        delete_response = self.client.post(
            reverse("request_delete", args=[self.registration.pk])
        )

        self.assertRedirects(delete_response, reverse("admin_dashboard"))
        self.assertFalse(
            ServiceRegistration.objects.filter(pk=self.registration.pk).exists()
        )

    def test_staff_can_create_update_and_delete_events(self):
        user = get_user_model().objects.create_user(
            username="staff",
            password="test-password"
        )
        self.client.force_login(user)
        event_data = {
            "title": "New Service Event",
            "description": "Help the local community.",
            "requirements": "Bring water.",
            "priorities": "All Year Levels",
            "location": "Town Hall",
            "event_date": "December 26, 2026 at 8:00 AM",
            "registration_deadline": "December 20, 2026 at 5:00 PM",
            "decision_deadline": "December 22, 2026 at 5:00 PM",
            "max_slots": 25
        }

        create_response = self.client.post(
            reverse("event_create"),
            event_data
        )

        self.assertRedirects(create_response, reverse("event_list"))
        service = CommunityService.objects.get(title="New Service Event")

        event_data["title"] = "Updated Service Event"
        update_response = self.client.post(
            reverse("event_update", args=[service.pk]),
            event_data
        )

        self.assertRedirects(update_response, reverse("event_list"))
        service.refresh_from_db()
        self.assertEqual(service.title, "Updated Service Event")

        delete_response = self.client.post(
            reverse("event_delete", args=[service.pk])
        )

        self.assertRedirects(delete_response, reverse("event_list"))
        self.assertFalse(
            CommunityService.objects.filter(pk=service.pk).exists()
        )

    def test_authenticated_api_lists_and_creates_registrations(self):
        user = get_user_model().objects.create_user(
            username="staff",
            password="test-password"
        )
        self.client.force_login(user)

        list_response = self.client.get(reverse("api_registration_list"))
        listed = list_response.json()

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(listed["count"], 1)
        self.assertEqual(listed["registrations"][0]["service__title"], "Food Drive")

        create_response = self.client.post(
            reverse("api_registration_list"),
            data=json.dumps({
                "service_id": self.service.pk,
                "student_name": "API Student",
                "year_and_section": "2B",
                "email": "api@example.com"
            }),
            content_type="application/json"
        )

        self.assertEqual(create_response.status_code, 201)
        self.assertEqual(create_response.json()["status"], "Pending")
