from django import forms
from catalog.imaging import fit_upload
from catalog.models import Banner, Material, SiteSettings, Sofa

BASE = ("w-full rounded-lg border border-stone-300 bg-white px-3 py-2 text-sm "
        "focus:border-olive focus:outline-none focus:ring-1 focus:ring-olive")


class Styled:
    def _style(self):
        for f in self.fields.values():
            w = f.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs["class"] = "h-4 w-4 rounded border-stone-300 text-olive"
            elif isinstance(w, forms.FileInput):
                w.attrs["class"] = "block w-full text-sm file:mr-3 file:rounded-lg file:border-0 file:bg-stone-200 file:px-3 file:py-2"
            else:
                w.attrs["class"] = BASE


class SofaForm(Styled, forms.ModelForm):
    class Meta:
        model = Sofa
        fields = ["name", "category", "dimensions", "height_cm", "description", "structure",
                  "comfort", "image", "show_name", "is_active", "is_featured"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._style()
        self.fields["image"].widget.attrs.update({"accept": "image/*", "data-crop": "2:1", "data-w": "1600", "data-h": "800"})

    def clean_image(self):
        return fit_upload(self.cleaned_data.get("image"), 1600, 800)


class MaterialForm(Styled, forms.ModelForm):
    class Meta:
        model = Material
        fields = ["name", "description", "image", "order", "is_active"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._style()
        self.fields["image"].widget.attrs.update({"accept": "image/*", "data-crop": "4:3", "data-w": "800", "data-h": "600"})

    def clean_image(self):
        return fit_upload(self.cleaned_data.get("image"), 800, 600)


class SettingsForm(Styled, forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = "__all__"
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}
        labels = {"whatsapp": "WhatsApp number (with country code, e.g. +91 97477 78892)"}

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._style()


class BannerForm(Styled, forms.ModelForm):
    class Meta:
        model = Banner
        fields = ["image", "order", "is_active"]

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._style()
        self.fields["image"].widget.attrs.update({"accept": "image/*", "data-crop": "16:9", "data-w": "1920", "data-h": "1080"})

    def clean_image(self):
        return fit_upload(self.cleaned_data.get("image"), 1920, 1080)
