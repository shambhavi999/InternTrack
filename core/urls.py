from django.urls import path
from . import views

urlpatterns = [

    # =========================
    # Internships
    # =========================
    path("", views.internship_list, name="internship_list"),
    path("add/", views.add_internship, name="add_internship"),
    path("edit/<int:pk>/", views.edit_internship, name="edit_internship"),
    path("delete/<int:pk>/", views.delete_internship, name="delete_internship"),

    # =========================
    # Dashboard
    # =========================
    path("dashboard/", views.dashboard_view, name="dashboard"),

    # =========================
    # Projects
    # =========================
    path("projects/", views.project_list, name="project_list"),
    path("projects/add/", views.add_project, name="add_project"),
    path("projects/edit/<int:pk>/", views.edit_project, name="edit_project"),
    path("projects/delete/<int:pk>/", views.delete_project, name="delete_project"),
    path("streak/", views.streak_view, name="streak"),
    path("reminders/", views.reminders_view, name="reminders"),
    path("reminders/add/", views.add_reminder, name="add_reminder"),
    path("reminders/toggle/<int:pk>/", views.toggle_reminder, name="toggle_reminder"),
    path("reminders/delete/<int:pk>/", views.delete_reminder, name="delete_reminder"),
    path("goals/", views.goals_view, name="goals"),
    path("goals/add/", views.add_goal, name="add_goal"),
    path("goals/toggle/<int:pk>/", views.toggle_goal, name="toggle_goal"),
    path("goals/delete/<int:pk>/", views.delete_goal, name="delete_goal"),
    path("signup/", views.signup_view, name="signup"),



]