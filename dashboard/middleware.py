
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone


class UserTimeZoneMiddleware(MiddlewareMixin):

    def process_request(self, request):
        tzname = request.COOKIES.get("ontrack_timezone")

        if tzname:
            try:
                timezone.activate(ZoneInfo(tzname))
            except (ZoneInfoNotFoundError, ValueError):
                timezone.deactivate()
        else:
            timezone.deactivate()

    def process_response(self, request, response):
        timezone.deactivate()
        return response
