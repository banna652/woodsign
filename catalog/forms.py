import re
from django import forms
from .models import Enquiry, Material, Sofa

INPUT = ("w-full rounded-lg border border-stone-300 bg-white px-3 py-2.5 text-[15px] "
         "placeholder:text-stone-400 focus:border-olive focus:outline-none focus:ring-1 focus:ring-olive")


class EnquiryForm(forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))  # honeypot

    class Meta:
        model = Enquiry
        fields = ["customer_type", "name", "business_name", "phone", "email", "city",
                  "sofa", "material", "quantity", "message"]
        widgets = {
            "customer_type": forms.RadioSelect(attrs={"class": "peer sr-only"}),
            "name": forms.TextInput(attrs={"placeholder": "Full name", "autocomplete": "name"}),
            "business_name": forms.TextInput(attrs={"placeholder": "Shop or company name"}),
            "phone": forms.TextInput(attrs={"placeholder": "e.g. 98765 43210", "type": "tel", "inputmode": "tel", "autocomplete": "tel"}),
            "email": forms.EmailInput(attrs={"placeholder": "name@example.com", "autocomplete": "email"}),
            "city": forms.TextInput(attrs={"placeholder": "City / town"}),
            "quantity": forms.NumberInput(attrs={"placeholder": "e.g. 10", "min": 1}),
            "message": forms.Textarea(attrs={"rows": 3, "placeholder": "Sizes, colours, delivery location or any request"}),
        }
        error_messages = {
            "name": {"required": "Please enter your name."},
            "phone": {"required": "Please enter a phone number we can call or WhatsApp."},
            "email": {"invalid": "Please enter a valid email address, or leave it empty."},
            "quantity": {"invalid": "Please enter a whole number, or leave it empty."},
        }

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fields["customer_type"].required = False
        self.fields["customer_type"].choices = Enquiry.TYPES
        self.fields["customer_type"].initial = Enquiry.RETAIL
        self.fields["sofa"].queryset = Sofa.objects.filter(is_active=True).order_by("name")
        self.fields["material"].queryset = Material.objects.filter(is_active=True)
        self.fields["sofa"].empty_label = "Not sure yet"
        self.fields["material"].empty_label = "Not sure yet"
        self.fields["quantity"].label = "Approx. quantity (pieces or sets)"
        for n, f in self.fields.items():
            if n not in ("customer_type", "website"):
                f.widget.attrs["class"] = INPUT

    def clean_customer_type(self):
        return self.cleaned_data.get("customer_type") or Enquiry.RETAIL

    def clean_phone(self):
        v = self.cleaned_data["phone"].strip()
        digits = re.sub(r"\D", "", v)
        if not re.fullmatch(r"[0-9+\-\s()]+", v) or not 7 <= len(digits) <= 15:
            raise forms.ValidationError("Please enter a valid phone number (7 to 15 digits).")
        return v

    def clean(self):
        d = super().clean()
        if d.get("customer_type") in (Enquiry.SHOP, Enquiry.OTHER) and not (d.get("business_name") or "").strip():
            self.add_error("business_name", "Please enter your shop or company name.")
        return d
