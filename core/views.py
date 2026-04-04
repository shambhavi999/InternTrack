from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q, Avg
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from datetime import timedelta



from datetime import date, timedelta
from django.contrib import messages
from django.shortcuts import render, redirect
from .models import Streak

from .models import Internship, Project, Streak, Reminder, Goal
from .forms import InternshipForm, ProjectForm, ReminderForm, GoalForm



# =========================
# INTERNSHIP LIST
# =========================
@login_required
def internship_list(request):
    internships = Internship.objects.filter(user=request.user)

    query = request.GET.get("q")
    if query:
        internships = internships.filter(
            Q(company_name__icontains=query) |
            Q(role__icontains=query) |
            Q(location__icontains=query) |
            Q(status__icontains=query)
        )

    status_filter = request.GET.get("status")
    if status_filter:
        internships = internships.filter(status=status_filter)

    sort = request.GET.get("sort")
    if sort == "oldest":
        internships = internships.order_by("id")
    elif sort == "stipend_high":
        internships = internships.order_by("-stipend")
    elif sort == "stipend_low":
        internships = internships.order_by("stipend")
    else:
        internships = internships.order_by("-id")

    all_internships = Internship.objects.filter(user=request.user)

    internships_total = all_internships.count()
    offer_received_count = all_internships.filter(status="offer_received").count()
    joined_count = all_internships.filter(status="joined").count()
    rejected_count = all_internships.filter(status="rejected").count()

    context = {
        "internships": internships,
        "query": query,
        "status_filter": status_filter,
        "sort": sort,
        "internships_total": internships_total,
        "offer_received_count": offer_received_count,
        "joined_count": joined_count,
        "rejected_count": rejected_count,
    }
    return render(request, "internship_list.html", context)


# =========================
# ADD INTERNSHIP
# =========================
@login_required
def add_internship(request):
    if request.method == "POST":
        form = InternshipForm(request.POST)
        if form.is_valid():
            internship = form.save(commit=False)
            internship.user = request.user
            internship.save()
            messages.success(request, "Internship added successfully ✅")
            return redirect("internship_list")
    else:
        form = InternshipForm()

    return render(request, "add_internship.html", {"form": form})


# =========================
# EDIT INTERNSHIP
# =========================
@login_required
def edit_internship(request, pk):
    internship = get_object_or_404(Internship, pk=pk, user=request.user)

    if request.method == "POST":
        form = InternshipForm(request.POST, instance=internship)
        if form.is_valid():
            form.save()
            messages.success(request, "Internship updated successfully ✨")
            return redirect("internship_list")
    else:
        form = InternshipForm(instance=internship)

    return render(
        request,
        "edit_internship.html",
        {
            "form": form,
            "internship": internship,
        },
    )


# =========================
# DELETE INTERNSHIP
# =========================
@login_required
def delete_internship(request, pk):
    internship = get_object_or_404(Internship, pk=pk, user=request.user)

    if request.method == "POST":
        internship.delete()
        messages.success(request, "Internship deleted successfully 🗑")
        return redirect("internship_list")

    return render(request, "delete_internship.html", {"internship": internship})


# =========================
# DASHBOARD
# =========================
from datetime import timedelta
from django.utils import timezone
from django.db.models import Avg
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Internship, Project, Streak, Reminder, Goal


@login_required
def dashboard_view(request):
    today = timezone.localdate()

    internships = Internship.objects.filter(user=request.user)
    projects = Project.objects.filter(user=request.user)
    reminders = Reminder.objects.filter(user=request.user)
    goals = Goal.objects.filter(user=request.user)

    total_internships = internships.count()
    projects_total = projects.count()

    projects_completed = projects.filter(status="completed").count()
    projects_in_progress = projects.filter(status="in_progress").count()

    pending_reminders = reminders.filter(is_completed=False)
    reminders_total = pending_reminders.count()
    today_reminders = pending_reminders.filter(reminder_date=today)

    completed_goals = goals.filter(is_completed=True).count()
    pending_goals = goals.filter(is_completed=False).count()

    avg_stipend = internships.aggregate(avg=Avg("stipend"))["avg"] or 0

    streak_obj, created = Streak.objects.get_or_create(user=request.user)
    streak_current = streak_obj.current_streak
    streak_best = streak_obj.best_streak

    recent_internships = internships.order_by("-id")[:4]
    recent_goals = goals.order_by("-id")[:2]
    upcoming_reminders = pending_reminders.order_by("reminder_date", "reminder_time")[:3]

    internship_success_rate = 0
    if total_internships > 0:
        success_count = internships.filter(status__in=["offer_received", "joined"]).count()
        internship_success_rate = round((success_count / total_internships) * 100)

    project_completion_rate = 0
    if projects_total > 0:
        project_completion_rate = round((projects_completed / projects_total) * 100)

    goals_completion_rate = 0
    total_goals = goals.count()
    if total_goals > 0:
        goals_completion_rate = round((completed_goals / total_goals) * 100)

    context = {
        "total_internships": total_internships,
        "projects_total": projects_total,
        "projects_completed": projects_completed,
        "projects_in_progress": projects_in_progress,
        "reminders_total": reminders_total,
        "today_reminders": today_reminders,
        "pending_goals": pending_goals,
        "completed_goals": completed_goals,
        "avg_stipend": int(avg_stipend) if avg_stipend else 0,
        "streak_current": streak_current,
        "streak_best": streak_best,
        "recent_internships": recent_internships,
        "recent_goals": recent_goals,
        "upcoming_reminders": upcoming_reminders,
        "internship_success_rate": internship_success_rate,
        "project_completion_rate": project_completion_rate,
        "goals_completion_rate": goals_completion_rate,
    }
    return render(request, "dashboard.html", context)

# =========================
# SIGNUP
# =========================
def signup_view(request):
    if request.user.is_authenticated:
        return redirect("internship_list")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        form.fields["username"].widget.attrs.update({"class": "auth-input"})
        form.fields["password1"].widget.attrs.update({"class": "auth-input"})
        form.fields["password2"].widget.attrs.update({"class": "auth-input"})

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created successfully 🎉")
            return redirect("internship_list")
    else:
        form = UserCreationForm()
        form.fields["username"].widget.attrs.update({"class": "auth-input"})
        form.fields["password1"].widget.attrs.update({"class": "auth-input"})
        form.fields["password2"].widget.attrs.update({"class": "auth-input"})

    return render(request, "signup.html", {"form": form})


# =========================
# LOGIN
# =========================
def login_view(request):
    if request.user.is_authenticated:
        return redirect("internship_list")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Login successful ✅")
            return redirect("internship_list")
        else:
            messages.error(request, "Invalid username or password ❌")

    return render(request, "login.html")


# =========================
# LOGOUT
# =========================
@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully 👋")
    return redirect("login")


# =========================
# PROJECT LIST
# =========================
@login_required
def project_list(request):
    projects = Project.objects.filter(user=request.user).order_by("-created_at")

    query = request.GET.get("q")
    if query:
        projects = projects.filter(
            Q(title__icontains=query) |
            Q(tech_stack__icontains=query) |
            Q(notes__icontains=query)
        )

    current_status = request.GET.get("status")
    if current_status:
        projects = projects.filter(status=current_status)

    all_projects = Project.objects.filter(user=request.user)

    projects_total = all_projects.count()
    projects_completed = all_projects.filter(status="completed").count()
    projects_in_progress = all_projects.filter(status="in_progress").count()

    context = {
        "projects": projects,
        "projects_total": projects_total,
        "projects_completed": projects_completed,
        "projects_in_progress": projects_in_progress,
        "query": query,
        "current_status": current_status,
    }
    return render(request, "project_list.html", context)


# =========================
# ADD PROJECT
# =========================
@login_required
def add_project(request):
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.user = request.user
            project.save()
            messages.success(request, "Project added successfully ✅")
            return redirect("project_list")
    else:
        form = ProjectForm()

    return render(request, "add_project.html", {"form": form})


# =========================
# EDIT PROJECT
# =========================
@login_required
def edit_project(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)

    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, "Project updated successfully ✨")
            return redirect("project_list")
    else:
        form = ProjectForm(instance=project)

    return render(
        request,
        "edit_project.html",
        {
            "form": form,
            "project": project,
        },
    )


# =========================
# DELETE PROJECT
# =========================
@login_required
def delete_project(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)

    if request.method == "POST":
        project.delete()
        messages.success(request, "Project deleted successfully 🗑")
        return redirect("project_list")

    return render(request, "delete_project.html", {"project": project})

@login_required
def streak_view(request):
    today = timezone.localdate()
    streak_obj, created = Streak.objects.get_or_create(user=request.user)

    checked_in_today = streak_obj.last_check_in == today

    if request.method == "POST":
        if streak_obj.last_check_in == today:
            messages.info(request, "You already checked in today ✅")
            return redirect("streak")

        if streak_obj.last_check_in == today - timedelta(days=1):
            streak_obj.current_streak += 1
        elif streak_obj.last_check_in == today:
            pass
        else:
            streak_obj.current_streak = 1

        if streak_obj.current_streak > streak_obj.best_streak:
            streak_obj.best_streak = streak_obj.current_streak

        streak_obj.last_check_in = today
        streak_obj.save()

        messages.success(request, "Checked in successfully 🔥")
        return redirect("streak")

    context = {
        "current_streak": streak_obj.current_streak,
        "best_streak": streak_obj.best_streak,
        "last_check_in": streak_obj.last_check_in,
        "checked_in_today": checked_in_today,
    }
    return render(request, "streak.html", context)







@login_required
def reminders_view(request):
    today = timezone.localdate()

    reminders = Reminder.objects.filter(user=request.user).order_by(
        "is_completed", "reminder_date", "reminder_time", "-id"
    )

    pending_reminders = reminders.filter(is_completed=False)
    completed_reminders = reminders.filter(is_completed=True)

    today_reminders = pending_reminders.filter(reminder_date=today)
    overdue_total = pending_reminders.filter(reminder_date__lt=today).count()
    upcoming_count = pending_reminders.filter(
        reminder_date__gte=today,
        reminder_date__lte=today + timedelta(days=7)
    ).count()

    context = {
        "reminders": reminders,
        "reminders_total": pending_reminders.count(),
        "completed_total": completed_reminders.count(),
        "today_reminders": today_reminders,
        "overdue_total": overdue_total,
        "upcoming_count": upcoming_count,
    }
    return render(request, "reminders.html", context)


@login_required
def add_reminder(request):
    if request.method == "POST":
        form = ReminderForm(request.POST)
        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.user = request.user
            reminder.save()
            messages.success(request, "Reminder added successfully 🔔")
            return redirect("reminders")
    else:
        form = ReminderForm()

    return render(request, "add_reminder.html", {"form": form})


@login_required
def toggle_reminder(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk, user=request.user)
    reminder.is_completed = not reminder.is_completed
    reminder.save()

    if reminder.is_completed:
        messages.success(request, "Reminder marked as completed ✅")
    else:
        messages.success(request, "Reminder marked as pending again ↩️")

    return redirect("reminders")


@login_required
def delete_reminder(request, pk):
    reminder = get_object_or_404(Reminder, pk=pk, user=request.user)

    if request.method == "POST":
        reminder.delete()
        messages.success(request, "Reminder deleted successfully 🗑️")
        return redirect("reminders")

    return render(request, "delete_reminder.html", {"reminder": reminder})




@login_required
def goals_view(request):
    goals = Goal.objects.filter(user=request.user).order_by("is_completed", "target_date", "-created_at")

    total_goals = goals.count()
    completed_goals = goals.filter(is_completed=True).count()
    pending_goals = goals.filter(is_completed=False).count()

    context = {
        "goals": goals,
        "total_goals": total_goals,
        "completed_goals": completed_goals,
        "pending_goals": pending_goals,
    }
    return render(request, "goals.html", context)


@login_required
def add_goal(request):
    if request.method == "POST":
        form = GoalForm(request.POST)
        if form.is_valid():
            goal = form.save(commit=False)
            goal.user = request.user
            goal.save()
            messages.success(request, "Goal added successfully 🎯")
            return redirect("goals")
    else:
        form = GoalForm()

    return render(request, "add_goal.html", {"form": form})


@login_required
def toggle_goal(request, pk):
    goal = get_object_or_404(Goal, pk=pk, user=request.user)
    goal.is_completed = not goal.is_completed
    goal.save()

    if goal.is_completed:
        messages.success(request, "Goal marked as completed ✅")
    else:
        messages.success(request, "Goal marked as pending again ↩️")

    return redirect("goals")


@login_required
def delete_goal(request, pk):
    goal = get_object_or_404(Goal, pk=pk, user=request.user)

    if request.method == "POST":
        goal.delete()
        messages.success(request, "Goal deleted successfully 🗑")
        return redirect("goals")

    return render(request, "delete_goal.html", {"goal": goal})










