from django.urls import reverse
from allauth.account.views import PasswordSetView, PasswordChangeView


class OnTrackPasswordSetView(PasswordSetView):

    def get_default_success_url(self):
        return reverse('home')


class OnTrackPasswordChangeView(PasswordChangeView):

    def get_default_success_url(self):
        return reverse('home')
