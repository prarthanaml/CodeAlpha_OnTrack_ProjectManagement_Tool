
from django.contrib import admin
from django.urls import path, include

from dashboard.account_views import OnTrackPasswordSetView, OnTrackPasswordChangeView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Custom OnTrack password-set page
    path(
        'accounts/password/set/',
        OnTrackPasswordSetView.as_view(),
        name='ontrack_account_set_password'
    ),

    # Custom OnTrack password-change page
    path(
        'accounts/password/change/',
        OnTrackPasswordChangeView.as_view(),
        name='account_change_password'
    ),

    # Django Allauth authentication
    path('accounts/', include('allauth.urls')),

    # OnTrack application URLs
    path('', include('dashboard.urls')),
]
