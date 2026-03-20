from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q, Avg
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .models import Internship, Project, Streak, Reminder
from .forms import InternshipForm, ProjectForm, ReminderForm



# =========================
# INTERNSHIP LIST
# =========================
@login_required
def internship_list(request):
    internships = Internship.objects.filter(user=request.user)

    # Search
    query = request.GET.get("q", "").strip()
    if query:
        internships = internships.filter(
            Q(company_name__icontains=query) |
            Q(role__icontains=query) |
            Q(location__icontains=query) |
            Q(status__icontains=query)
        )

    # Filter by status
    status_filter = request.GET.get("status", "").strip()
    if status_filter:
        internships = internships.filter(status=status_filter)

    # Sort
    sort = request.GET.get("sort", "").strip()
    if sort == "oldest":
        internships = internships.order_by("id")
    elif sort == "stipend_high":
        internships = internships.order_by("-stipend")
    elif sort == "stipend_low":
        internships = internships.order_by("stipend")
    else:
        internships = internships.order_by("-id")

    context = {
        "internships": internships,
        "query": query,
        "status_filter": status_filter,
        "sort": sort,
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
        messages.success(request, "Internship deleted successfully 🗑️")
        return redirect("internship_list")

    return render(
        request,
        "delete_internship.html",
        {
            "internship": internship,
        },
    )


# =========================
# DASHBOARD
# =========================

@login_required
def dashboard_view(request):
    internships_qs = Internship.objects.filter(user=request.user)
    projects_qs = Project.objects.filter(user=request.user)
    reminders_qs = Reminder.objects.filter(user=request.user)

    # =========================
    # Internship stats
    # =========================
    total_internships = internships_qs.count()
    yet_to_join = internships_qs.filter(status__iexact="Yet to join").count()
    offer_received = internships_qs.filter(status__iexact="Offer received").count()
    joined = internships_qs.filter(status__iexact="joined earlier").count()
    rejected = internships_qs.filter(status__iexact="Rejected").count()

    avg_stipend = internships_qs.aggregate(a=Avg("stipend"))["a"] or 0
    recent_internships = internships_qs.order_by("-id")[:6]

    # =========================
    # Project stats
    # =========================
    projects_total = projects_qs.count()
    projects_completed = projects_qs.filter(status="completed").count()
    projects_in_progress = projects_qs.filter(status="in_progress").count()
    recent_projects = projects_qs.order_by("-created_at")[:5]

    # =========================
    # Streak
    # =========================
    streak_obj, created = Streak.objects.get_or_create(user=request.user)
    streak_current = streak_obj.current_streak
    streak_best = streak_obj.best_streak

    # =========================
    # Reminders
    # =========================
    today = timezone.localdate()
    reminders_total = reminders_qs.filter(is_completed=False).count()
    upcoming_reminders = reminders_qs.filter(
        is_completed=False,
        reminder_date__gte=today
    ).order_by("reminder_date", "reminder_time")[:5]

    context = {
        "total_internships": total_internships,
        "yet_to_join": yet_to_join,
        "offer_received": offer_received,
        "joined": joined,
        "rejected": rejected,
        "avg_stipend": avg_stipend,
        "recent_internships": recent_internships,

        "projects_total": projects_total,
        "projects_completed": projects_completed,
        "projects_in_progress": projects_in_progress,
        "recent_projects": recent_projects,

        "streak_current": streak_current,
        "streak_best": streak_best,

        "reminders_total": reminders_total,
        "upcoming_reminders": upcoming_reminders,

        # optional aliases for older template compatibility
        "streak_days": streak_current,
        "best_streak": streak_best,
        "total_projects": projects_total,
        "completed_projects": projects_completed,
        "reminders_count": reminders_total,

        "count_joined": joined,
        "count_yet_to_join": yet_to_join,
        "count_offer": offer_received,
        "count_rejected": rejected,

        "joined_count": joined,
        "yet_to_join_count": yet_to_join,
        "offer_count": offer_received,
        "rejected_count": rejected,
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
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created successfully 🎉")
            return redirect("internship_list")
    else:
        form = UserCreationForm()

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

    projects_total = projects.count()
    projects_completed = projects.filter(status="completed").count()
    projects_in_progress = projects.filter(status="in_progress").count()

    context = {
        "projects": projects,
        "projects_total": projects_total,
        "projects_completed": projects_completed,
        "projects_in_progress": projects_in_progress,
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
        messages.success(request, "Project deleted successfully 🗑️")
        return redirect("project_list")

    return render(
        request,
        "delete_project.html",
        {
            "project": project,
        },
    )

@login_required
def streak_view(request):
    streak, created = Streak.objects.get_or_create(user=request.user)

    today = timezone.localdate()
    message = ""

    if request.method == "POST":
        if streak.last_check_in == today:
            message = "You already checked in today ✅"

        elif streak.last_check_in == today - timedelta(days=1):
            streak.current_streak += 1
            streak.last_check_in = today

            if streak.current_streak > streak.best_streak:
                streak.best_streak = streak.current_streak

            streak.save()
            message = "Great job! Your streak increased 🔥"

        else:
            streak.current_streak = 1
            streak.last_check_in = today

            if streak.current_streak > streak.best_streak:
                streak.best_streak = streak.current_streak

            streak.save()
            message = "New streak started today 🚀"

    context = {
        "streak_current": streak.current_streak,
        "streak_best": streak.best_streak,
        "last_check_in": streak.last_check_in,
        "message": message,
        "checked_in_today": streak.last_check_in == today,
    }
    return render(request, "streak.html", context)





@login_required
def reminders_view(request):
    reminders = Reminder.objects.filter(user=request.user).order_by("is_completed", "reminder_date", "reminder_time")

    today = timezone.localdate()
    reminders_total = reminders.filter(is_completed=False).count()
    completed_total = reminders.filter(is_completed=True).count()
    today_reminders = reminders.filter(reminder_date=today, is_completed=False).count()

    context = {
        "reminders": reminders,
        "reminders_total": reminders_total,
        "completed_total": completed_total,
        "today_reminders": today_reminders,
        "today": today,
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