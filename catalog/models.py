import re
from urllib.parse import quote_plus

from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class SiteSettings(models.Model):
    """One row only. Admin edits contact and social links from the dashboard."""
    phone = models.CharField(max_length=30, blank=True)
    whatsapp = models.CharField("WhatsApp number (with country code, digits only)", max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    instagram = models.URLField(blank=True)
    facebook = models.URLField(blank=True)
    youtube = models.URLField(blank=True)

    class Meta:
        verbose_name_plural = "Site settings"

    _URL = re.compile(r"https?://\S+")

    @property
    def whatsapp_digits(self):
        """WhatsApp number as digits only, so "+91 97477 78892" still makes a working wa.me link."""
        return re.sub(r"\D", "", self.whatsapp or "")

    @property
    def phone_href(self):
        return re.sub(r"[^\d+]", "", self.phone or "")

    @property
    def address_lines(self):
        """Address text without any web links (name, phone, street...)."""
        lines = (self._URL.sub("", l).strip(" ,") for l in (self.address or "").splitlines())
        return [l for l in lines if l]

    @property
    def map_url(self):
        """The Google Maps link pasted in the address, or a Maps search for the address text."""
        m = self._URL.search(self.address or "")
        if m:
            return m.group(0).rstrip(".,);")
        if self.address_lines:
            return "https://www.google.com/maps/search/?api=1&query=" + quote_plus(", ".join(self.address_lines))
        return ""

    @classmethod
    def get(cls):
        return cls.objects.first() or cls.objects.create()

    def __str__(self):
        return "Site settings"


class Material(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="materials/", blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def save(self, *a, **kw):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*a, **kw)

    def __str__(self):
        return self.name


class Sofa(models.Model):
    CORNER, CURVED, SET = "corner", "curved", "set"
    CATEGORIES = [(CORNER, "Corner & L-shape"), (CURVED, "Curved"), (SET, "Sofa sets (3 + 2)")]

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    category = models.CharField(max_length=10, choices=CATEGORIES, default=SET)
    description = models.TextField(blank=True)
    dimensions = models.CharField(max_length=200, help_text="e.g. L-shape · 320 cm × 260 cm")
    height_cm = models.PositiveIntegerField(null=True, blank=True)
    structure = models.CharField(max_length=120, default="Treated Mahogany")
    comfort = models.CharField(max_length=160, default="Pocketed spring + SS / sandwich forming option")
    image = models.ImageField("Main photo", upload_to="sofas/")
    show_name = models.BooleanField("Show name on photo", default=True,
                                    help_text="Prints the sofa name on the top-right of the photo. Turn off if the photo already has the name on it.")
    is_active = models.BooleanField("Show on website", default=True)
    is_featured = models.BooleanField("Show on home page", default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_featured", "name"]

    def save(self, *a, **kw):
        if not self.slug:
            base = slugify(self.name) or "sofa"
            slug, n = base, 2
            while Sofa.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*a, **kw)

    def get_absolute_url(self):
        return reverse("sofa_detail", args=[self.slug])

    def __str__(self):
        return self.name


class SofaImage(models.Model):
    sofa = models.ForeignKey(Sofa, related_name="gallery", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="sofas/gallery/")
    caption = models.CharField(max_length=120, blank=True)


class Enquiry(models.Model):
    RETAIL, SHOP, OTHER = "retail", "shop", "business"
    TYPES = [(RETAIL, "Individual customer"), (SHOP, "Shop / Dealer"), (OTHER, "Other business")]
    NEW, CONTACTED, QUOTED, CLOSED = "new", "contacted", "quoted", "closed"
    STATUSES = [(NEW, "New"), (CONTACTED, "Contacted"), (QUOTED, "Quoted"), (CLOSED, "Closed")]

    customer_type = models.CharField(max_length=10, choices=TYPES, default=RETAIL)
    name = models.CharField(max_length=100)
    business_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    city = models.CharField(max_length=80, blank=True)
    sofa = models.ForeignKey(Sofa, null=True, blank=True, on_delete=models.SET_NULL)
    material = models.ForeignKey(Material, null=True, blank=True, on_delete=models.SET_NULL)
    quantity = models.PositiveIntegerField(null=True, blank=True)
    message = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUSES, default=NEW, db_index=True)
    admin_note = models.TextField(blank=True)

    class Meta:
        ordering = ["-created"]
        verbose_name_plural = "Enquiries"

    @property
    def wa_number(self):
        d = "".join(c for c in self.phone if c.isdigit())
        return "91" + d if len(d) == 10 else d

    def __str__(self):
        return f"{self.name} ({self.phone})"


class Banner(models.Model):
    """Home page hero slides, managed by admin."""
    image = models.ImageField(upload_to="banners/", help_text="Wide landscape photo, about 1920 x 1080 px, under 500 KB.")
    title = models.CharField("Caption (optional)", max_length=80, blank=True)
    sofa = models.ForeignKey(Sofa, null=True, blank=True, on_delete=models.SET_NULL,
                             help_text="Optional. The caption links to this sofa.")
    order = models.PositiveIntegerField(default=0, help_text="Smaller number shows first.")
    is_active = models.BooleanField("Show on website", default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"Banner {self.pk}"
