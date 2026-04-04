from django import forms
from .models import Internship, Project
from .models import Internship, Project, Reminder, Goal


class InternshipForm(forms.ModelForm):
    class Meta:
        model = Internship
        fields = ["company_name", "role", "location", "stipend", "status", "applied_date"]
        widgets = {
            "company_name": forms.TextInput(attrs={"class": "ie-input"}),
            "role": forms.TextInput(attrs={"class": "ie-input"}),
            "location": forms.TextInput(attrs={"class": "ie-input"}),
            "stipend": forms.NumberInput(attrs={"class": "ie-input"}),
            "status": forms.Select(attrs={"class": "ie-select"}),
            "applied_date": forms.DateInput(attrs={"class": "ie-date", "type": "date"}),
        }


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["title", "tech_stack", "link", "notes", "status"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "ep-input"}),
            "tech_stack": forms.TextInput(attrs={"class": "ep-input"}),
            "link": forms.URLInput(attrs={"class": "ep-input"}),
            "notes": forms.Textarea(attrs={"class": "ep-textarea"}),
            "status": forms.Select(attrs={"class": "ep-select"}),
        }






class ReminderForm(forms.ModelForm):
    class Meta:
        model = Reminder
        fields = ["title", "reminder_date", "reminder_time", "priority", "category"]
        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter reminder title"
            }),
            "reminder_date": forms.DateInput(attrs={
                "type": "date"
            }),
            "reminder_time": forms.TimeInput(attrs={
                "type": "time"
            }),
            "priority": forms.Select(),
            "category": forms.Select(),
        }


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ["title", "target_date"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "ag-input"}),
            "target_date": forms.DateInput(attrs={"class": "ag-date", "type": "date"}),
        }

        