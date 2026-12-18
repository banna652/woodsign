from django.contrib import admin
from .models import Banner, Enquiry, Material, SiteSettings, Sofa, SofaImage

class GalleryInline(admin.TabularInline):
    model = SofaImage
    extra = 1

@admin.register(Sofa)
class SofaAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "is_active", "is_featured")
    inlines = [GalleryInline]

admin.site.register(Material)
admin.site.register(Enquiry)
admin.site.register(SiteSettings)
admin.site.register(Banner)
