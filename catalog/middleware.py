from django.conf import settings

from .views import not_found


class BrandedNotFoundMiddleware:
    """While DEBUG is on, Django answers unknown URLs with its yellow technical 404 page.
    Show the real Woodsign 404 page instead (media, static and JSON replies are left alone).
    With DEBUG off, Django already uses the Woodsign 404 page, so this does nothing."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if (
            response.status_code == 404
            and settings.DEBUG
            and response.get("Content-Type", "").startswith("text/html")
            and not request.path.startswith(tuple("/" + u.lstrip("/") for u in (settings.STATIC_URL, settings.MEDIA_URL)))
        ):
            return not_found(request)
        return response
