from .models import SiteSettings

def site(request):
    s = SiteSettings.get()
    wa = f"https://wa.me/{s.whatsapp_digits}" if s.whatsapp_digits else ""
    return {"site": s, "whatsapp_url": wa}
