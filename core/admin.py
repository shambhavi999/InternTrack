from django.contrib import admin
from .models import Internship

from .models import Project
admin.site.register(Project)

@admin.register(Internship)
class InternshipAdmin(admin.ModelAdmin):
    list_display = ("company_name", "role", "location", "status", "applied_date")
    ordering = ("-id",)   # newest first
    search_fields = ("company_name", "role", "location", "status")



    
from .models import  Streak
admin.site.register(Streak)
from .models import Reminder
admin.site.register(Reminder)
from .models import Goal
admin.site.register(Goal)