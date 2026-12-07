from django.db import models


class CommunityService(models.Model):
    title = models.CharField(max_length=150)
    description = models.TextField()
    requirements = models.TextField(
        help_text="Items to bring, fees, or preparations"
    )
    priorities = models.CharField(
        max_length=150,
        help_text="e.g., 4th Year Students, NSTP, All Year Levels"
    )
    location = models.CharField(max_length=150)
    event_date = models.CharField(max_length=150)
    registration_deadline = models.CharField(max_length=150)
    decision_deadline = models.CharField(
        max_length=150,
        verbose_name="Decision of Accepting and Declining Request Deadline"
    )
    max_slots = models.PositiveIntegerField(default=30)

    def __str__(self):
        return self.title


class ServiceRegistration(models.Model):
    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Accepted", "Accepted"),
        ("Denied", "Denied"),
    ]

    service = models.ForeignKey(
        CommunityService,
        on_delete=models.CASCADE,
        related_name="registrations"
    )
    student_name = models.CharField(max_length=100)
    year_and_section = models.CharField(max_length=50)
    email = models.EmailField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )
    admin_comment = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student_name} - {self.service.title}"
