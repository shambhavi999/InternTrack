from django.contrib.auth.models import User
from django.db import models


class Internship(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    company_name = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    stipend = models.CharField(max_length=100)
    applied_date = models.DateField()
    status = models.CharField(max_length=100)
    

    def save(self, *args, **kwargs):
        if self.company_name:
            self.company_name = self.company_name.strip().title()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.company_name


class Project(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("in_progress", "In Progress"),
        ("completed", "Completed"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="projects")
    title = models.CharField(max_length=120)
    tech_stack = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    link = models.URLField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
    

    from django.db import models
from django.contrib.auth.models import User


class Internship(models.Model):
    
    STATUS_CHOICES = [
    ("yet_to_join", "Yet to Join"),
    ("offer_received", "Offer Received"),
    ("joined", "Joined"),
    ("rejected", "Rejected"),
]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    company_name = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    location = models.CharField(max_length=200, blank=True)
    stipend = models.IntegerField(blank=True, null=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="yet to join")
    applied_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name


class Project(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("in_progress", "In Progress"),
        ("completed", "Completed"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="projects")
    title = models.CharField(max_length=120)
    tech_stack = models.CharField(max_length=200, blank=True)
    link = models.URLField(blank=True)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Streak(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="streak")
    current_streak = models.PositiveIntegerField(default=0)
    best_streak = models.PositiveIntegerField(default=0)
    last_check_in = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.current_streak}"
    
    
class Reminder(models.Model):
    PRIORITY_CHOICES = [
        ("urgent", "Urgent"),
        ("medium", "Medium"),
        ("low", "Low"),
        ("general", "General"),
    ]

    CATEGORY_CHOICES = [
        ("internship_application", "Internship Application"),
        ("interview_prep", "Interview Prep"),
        ("project_deadline", "Project Deadline"),
        ("networking", "Networking"),
        ("follow_up", "Follow-up"),
        ("personal", "Personal"),
        ("general", "General"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reminders")
    title = models.CharField(max_length=200)
    reminder_date = models.DateField(blank=True, null=True)
    reminder_time = models.TimeField(blank=True, null=True)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default="medium")
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES, default="general")
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["is_completed", "reminder_date", "reminder_time", "-id"]

    def __str__(self):
        return self.title


class Goal(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="goals")
    title = models.CharField(max_length=200)
    target_date = models.DateField(blank=True, null=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["is_completed", "target_date", "-created_at"]

    def __str__(self):
        return self.title


    