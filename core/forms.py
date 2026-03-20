from django import forms
from .models import Internship, Project
from .models import Internship, Project, Reminder


class InternshipForm(forms.ModelForm):
    applied_date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"})
    )

    class Meta:
        model = Internship
        fields = [
            "company_name",
            "role",
            "location",
            "stipend",
            "status",
            "applied_date",
        ]


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["title", "tech_stack", "link", "notes", "status"]



class ReminderForm(forms.ModelForm):
    reminder_date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"})
    )
    reminder_time = forms.TimeField(
        required=False,
        widget=forms.TimeInput(attrs={"type": "time"})
    )

    class Meta:
        model = Reminder
        fields = ["title", "reminder_date", "reminder_time"]

        