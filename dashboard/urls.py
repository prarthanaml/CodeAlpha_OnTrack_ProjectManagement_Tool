
from django.urls import path
from . import views

urlpatterns = [

    # HOME URL
    path('', views.home, name='home'),

    # PROJECT URLS
    path('projects/', views.projects_view, name='projects'),

    path(
        'projects/create/',
        views.create_project,
        name='create_project'
    ),

    path(
        'projects/edit/<int:project_id>/',
        views.edit_project,
        name='edit_project'
    ),

    path(
        'projects/delete/<int:project_id>/',
        views.delete_project,
        name='delete_project'
    ),

    # TASK URLS
    path(
        'tasks/create/',
        views.create_task,
        name='create_task'
    ),

    path(
        'tasks/',
        views.task_list,
        name='task_list'
    ),

    path(
        'tasks/edit/<int:task_id>/',
        views.edit_task,
        name='edit_task'
    ),

    path(
        'tasks/delete/<int:task_id>/',
        views.delete_task,
        name='delete_task'
    ),

    # CALENDAR URL
    path(
        'calendar/',
        views.calendar_view,
        name='calendar'
    ),

    # REPORTS URL
    path(
        'reports/',
        views.reports_view,
        name='reports'
    ),

    # AUTHENTICATION URLS
      path('register/', views.register_view, name='register'),
      path('login/', views.login_view, name='login'),
      path('logout/', views.logout_view, name='logout'),
      path('profile/', views.profile_view, name='profile'),

          # NOTIFICATION URLS
    path(
        'notifications/<int:notification_id>/read/',
        views.mark_notification_read,
        name='mark_notification_read'
    ),

    path(
        'notifications/read-all/',
        views.mark_all_notifications_read,
        name='mark_all_notifications_read'
    ),

    path(
    'notifications/api/',
    views.get_notifications,
    name='get_notifications'
),

]
