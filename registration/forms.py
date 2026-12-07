from django import forms
from .models import CommunityService, ServiceRegistration


class CommunityServiceForm(forms.ModelForm):
    class Meta:
        model = CommunityService
        fields = "__all__"
        widgets = {
            "event_date": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., December 10, 2026 at 8:00 AM"
                }
            ),
            "registration_deadline": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., December 10, 2026 at 8:00 AM"
                }
            ),
            "decision_deadline": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "e.g., December 10, 2026 at 8:00 AM"
                }
            ),
        }
        labels = {
            "decision_deadline": (
                "Decision of Accepting and Declining Request Deadline"
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class PublicRegistrationForm(forms.ModelForm):
    class Meta:
        model = ServiceRegistration
        fields = ["student_name", "year_and_section", "email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class AdminReviewForm(forms.ModelForm):
    class Meta:
        model = ServiceRegistration
        fields = ["status", "admin_comment"]
        widgets = {
            "admin_comment": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
