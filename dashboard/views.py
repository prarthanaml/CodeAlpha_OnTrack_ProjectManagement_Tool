
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.urls import reverse

from .models import Project, Task, Notification
from .forms import ProjectForm, TaskForm, RegistrationForm, ProfileForm

import calendar


# ==========================================
# HOME DASHBOARD
# ==========================================

@never_cache
@login_required
def home(request):
    projects = Project.objects.filter(owner=request.user)
    tasks = Task.objects.filter(project__owner=request.user)

    total_projects = projects.count()
    active_projects = projects.filter(status='active').count()
    completed_projects = projects.filter(status='completed').count()

    total_tasks = tasks.count()
    pending_tasks = tasks.filter(status='pending').count()
    in_progress_tasks = tasks.filter(status='in_progress').count()
    completed_tasks = tasks.filter(status='completed').count()

    today = timezone.localdate()
    upcoming_limit = today + timedelta(days=3)

    overdue_task_items = tasks.filter(
        due_date__lt=today
    ).exclude(status='completed')

    upcoming_task_items = tasks.filter(
        due_date__gte=today,
        due_date__lte=upcoming_limit
    ).exclude(status='completed')

    overdue_tasks = overdue_task_items.count()

    # Create overdue reminders once per user and task.
    for task in overdue_task_items:
        Notification.objects.get_or_create(
            user=request.user,
            task=task,
            notification_type='overdue',
            defaults={
                'title': 'Overdue task',
                'message': f'"{task.title}" is past its due date.',
            }
        )

    # Create upcoming deadline reminders once per user and task.
    for task in upcoming_task_items:
        Notification.objects.get_or_create(
            user=request.user,
            task=task,
            notification_type='upcoming',
            defaults={
                'title': 'Upcoming deadline',
                'message': f'"{task.title}" is due on {task.due_date:%d %b %Y}.',
            }
        )

    recent_projects = projects.order_by('-created_at')[:5]

    recent_tasks = tasks.select_related('project').order_by(
        '-created_at'
    )[:5]

    context = {
        'total_projects': total_projects,
        'active_projects': active_projects,
        'completed_projects': completed_projects,
        'total_tasks': total_tasks,
        'pending_tasks': pending_tasks,
        'in_progress_tasks': in_progress_tasks,
        'completed_tasks': completed_tasks,
        'overdue_tasks': overdue_tasks,
        'recent_projects': recent_projects,
        'recent_tasks': recent_tasks,
        'notifications': Notification.objects.filter(
            user=request.user
        ).select_related('task')[:10],
        'unread_notification_count': Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count(),
    }

    return render(request, 'dashboard/home.html', context)


# ==========================================
# VIEW ALL PROJECTS
# ==========================================

@never_cache
@login_required
def projects_view(request):
    projects = Project.objects.filter(owner=request.user)

    selected_status = request.GET.get('status', '')
    if selected_status == 'active':
        projects = projects.filter(status='active')

    projects = projects.prefetch_related('tasks').order_by('-created_at')

    return render(request, 'dashboard/projects.html', {
        'projects': projects,
        'selected_status': selected_status,
    })


# ==========================================
# CREATE NEW PROJECT
# ==========================================

@never_cache
@login_required
def create_project(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)

        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            return redirect('projects')
    else:
        form = ProjectForm()

    return render(request, 'dashboard/create_project.html', {
        'form': form
    })


# ==========================================
# EDIT EXISTING PROJECT
# ==========================================

@never_cache
@login_required
def edit_project(request, project_id):
    project = get_object_or_404(
        Project,
        id=project_id,
        owner=request.user
    )

    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)

        if form.is_valid():
            form.save()
            return redirect('projects')
    else:
        form = ProjectForm(instance=project)

    return render(request, 'dashboard/edit_project.html', {
        'form': form,
        'project': project
    })


# ==========================================
# DELETE EXISTING PROJECT
# ==========================================

@never_cache
@login_required
def delete_project(request, project_id):
    project = get_object_or_404(
        Project,
        id=project_id,
        owner=request.user
    )

    if request.method == 'POST':
        project.delete()
        return redirect('projects')

    return render(request, 'dashboard/delete_project.html', {
        'project': project
    })


# ==========================================
# CREATE NEW TASK
# ==========================================

@never_cache
@login_required
def create_task(request):
    if request.method == 'POST':
        form = TaskForm(request.POST, user=request.user)

        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = TaskForm(user=request.user)

    return render(request, 'dashboard/create_task.html', {
        'form': form
    })


# ==========================================
# VIEW ALL TASKS
# ==========================================

@never_cache
@login_required
def task_list(request):
    tasks = Task.objects.filter(
        project__owner=request.user
    ).select_related('project').order_by('-created_at')

    search_query = request.GET.get('search', '')
    selected_status = request.GET.get('status', '')
    selected_priority = request.GET.get('priority', '')
    overdue_only = request.GET.get('overdue') == '1'

    if search_query:
        tasks = tasks.filter(
            Q(title__icontains=search_query) |
            Q(project__title__icontains=search_query)
        )

    if selected_status:
        tasks = tasks.filter(status=selected_status)

    if selected_priority:
        tasks = tasks.filter(priority=selected_priority)

    if overdue_only:
        tasks = tasks.filter(
            due_date__lt=timezone.localdate()
        ).exclude(status='completed')

    context = {
        'tasks': tasks,
        'search_query': search_query,
        'selected_status': selected_status,
        'selected_priority': selected_priority,
        'overdue_only': overdue_only,
    }

    return render(request, 'dashboard/task_list.html', context)


# ==========================================
# CALENDAR
# ==========================================

@never_cache
@login_required
def calendar_view(request):
    # Use the browser's IANA timezone (for example, Europe/Paris or
    # America/Los_Angeles). This supports any timezone available to ZoneInfo.
    # If the browser timezone cookie is not available or is invalid, use
    # Django's configured default timezone rather than forcing one country.
    client_timezone = request.COOKIES.get('ontrack_timezone')
    try:
        calendar_timezone = ZoneInfo(client_timezone) if client_timezone else timezone.get_default_timezone()
    except (ZoneInfoNotFoundError, ValueError, TypeError):
        calendar_timezone = timezone.get_default_timezone()

    today = timezone.now().astimezone(calendar_timezone).date()

    try:
        year = int(request.GET.get('year', today.year))
        month = int(request.GET.get('month', today.month))

        if not 1 <= month <= 12 or not 1 <= year <= 9999:
            raise ValueError

    except (ValueError, TypeError):
        year = today.year
        month = today.month

    cal = calendar.Calendar(firstweekday=0)
    month_days = cal.monthdayscalendar(year, month)

    tasks = Task.objects.filter(
        project__owner=request.user,
        due_date__year=year,
        due_date__month=month
    ).select_related('project')

    tasks_by_day = {}

    for task in tasks:
        tasks_by_day.setdefault(task.due_date.day, []).append(task)

    weeks = []

    for week in month_days:
        week_data = []

        for day in week:
            week_data.append({
                'day': day,
                'tasks': tasks_by_day.get(day, []) if day else [],
                'is_today': (
                    day == today.day and
                    month == today.month and
                    year == today.year
                ) if day else False
            })

        weeks.append(week_data)

    previous_month = month - 1 if month > 1 else 12
    previous_year = year if month > 1 else year - 1

    next_month = month + 1 if month < 12 else 1
    next_year = year if month < 12 else year + 1

    context = {
        'weeks': weeks,
        'month': month,
        'month_name': calendar.month_name[month],
        'year': year,
        'previous_month': previous_month,
        'previous_year': previous_year,
        'next_month': next_month,
        'next_year': next_year,
    }

    return render(request, 'dashboard/calendar.html', context)


# ==========================================
# REPORTS
# ==========================================

@never_cache
@login_required
def reports_view(request):
    projects = Project.objects.filter(owner=request.user)
    tasks = Task.objects.filter(project__owner=request.user)

    total_projects = projects.count()
    active_projects = projects.filter(status='active').count()
    completed_projects = projects.filter(status='completed').count()
    on_hold_projects = projects.filter(status='on_hold').count()

    total_tasks = tasks.count()
    pending_tasks = tasks.filter(status='pending').count()
    in_progress_tasks = tasks.filter(status='in_progress').count()
    completed_tasks = tasks.filter(status='completed').count()

    overdue_tasks = tasks.filter(
        due_date__lt=timezone.localdate()
    ).exclude(status='completed').count()

    completion_rate = (
        round((completed_tasks / total_tasks) * 100)
        if total_tasks > 0 else 0
    )

    low_priority = tasks.filter(priority='low').count()
    medium_priority = tasks.filter(priority='medium').count()
    high_priority = tasks.filter(priority='high').count()
    urgent_priority = tasks.filter(priority='urgent').count()

    context = {
        'total_projects': total_projects,
        'active_projects': active_projects,
        'completed_projects': completed_projects,
        'on_hold_projects': on_hold_projects,
        'total_tasks': total_tasks,
        'pending_tasks': pending_tasks,
        'in_progress_tasks': in_progress_tasks,
        'completed_tasks': completed_tasks,
        'overdue_tasks': overdue_tasks,
        'completion_rate': completion_rate,
        'low_priority': low_priority,
        'medium_priority': medium_priority,
        'high_priority': high_priority,
        'urgent_priority': urgent_priority,
    }

    return render(request, 'dashboard/reports.html', context)


# ==========================================
# EDIT TASK
# ==========================================

@never_cache
@login_required
def edit_task(request, task_id):
    task = get_object_or_404(
        Task,
        id=task_id,
        project__owner=request.user
    )

    if request.method == 'POST':
        previous_status = task.status
        form = TaskForm(
            request.POST,
            instance=task,
            user=request.user
        )

        if form.is_valid():
            updated_task = form.save()

            # Notify the owner when a task is changed to completed.
            if (
                previous_status != 'completed'
                and updated_task.status == 'completed'
            ):
                Notification.objects.get_or_create(
                    user=request.user,
                    task=updated_task,
                    notification_type='completed',
                    defaults={
                        'title': 'Task completed',
                        'message': f'"{updated_task.title}" has been completed.',
                    }
                )

            return redirect('task_list')
    else:
        form = TaskForm(instance=task, user=request.user)

    return render(request, 'dashboard/edit_task.html', {
        'form': form,
        'task': task
    })


# ==========================================
# DELETE TASK
# ==========================================

@never_cache
@login_required
def delete_task(request, task_id):
    task = get_object_or_404(
        Task,
        id=task_id,
        project__owner=request.user
    )

    if request.method == 'POST':
        task.delete()
        return redirect('task_list')

    return render(request, 'dashboard/delete_task.html', {
        'task': task
    })


# ==========================================
# USER REGISTRATION
# ==========================================

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user, backend='dashboard.backends.EmailBackend')
            return redirect('home')
    else:
        form = RegistrationForm()

    return render(request, 'dashboard/register.html', {
        'form': form
    })


# ==========================================
# USER LOGIN
# ==========================================

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    error_message = ''

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=email,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        error_message = 'Invalid email or password.'

    return render(request, 'dashboard/login.html', {
        'error_message': error_message
    })


# ==========================================
# USER LOGOUT
# ==========================================

@never_cache
@login_required
@require_POST
def logout_view(request):
    logout(request)
    return redirect('login')

# ==========================================
# USER PROFILE
# ==========================================

@never_cache
@login_required
def profile_view(request):

    if request.method == 'POST':
        form = ProfileForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Your username has been updated successfully!"
            )
            return redirect('profile')

    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'dashboard/profile.html', {
        'form': form
    })
    # ==========================================
# MARK ONE NOTIFICATION AS READ
# ==========================================

@never_cache
@login_required
@require_POST
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(
        Notification,
        id=notification_id,
        user=request.user
    )

    notification.is_read = True
    notification.save(update_fields=['is_read'])

    return redirect('home')

@never_cache
@login_required
def get_notifications(request):
    notifications = Notification.objects.filter(
        user=request.user
    ).order_by('-created_at')[:10]

    data = []

    for notification in notifications:
        data.append({
            'id': notification.id,
            'title': notification.title,
            'message': notification.message,
            'type': notification.notification_type,
            'is_read': notification.is_read,
            'created_at': notification.created_at.isoformat(),
            'task_url': (
                reverse('edit_task', args=[notification.task_id])
                if notification.task_id
                else None
            ),
        })

    unread_count = Notification.objects.filter(
        user=request.user,
        is_read=False
    ).count()

    return JsonResponse({
        'notifications': data,
        'unread_count': unread_count,
    })


# ==========================================
# MARK ALL NOTIFICATIONS AS READ
# ==========================================

@never_cache
@login_required
@require_POST
def mark_all_notifications_read(request):
    Notification.objects.filter(
        user=request.user,
        is_read=False
    ).update(is_read=True)

    return redirect('home')
