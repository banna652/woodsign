import csv

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponse, JsonResponse
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.decorators import method_decorator
from django.views import View

from catalog.imaging import fit_upload
from catalog.models import Banner, Enquiry, Material, SiteSettings, Sofa, SofaImage
from .forms import BannerForm, MaterialForm, SettingsForm, SofaForm

staff = staff_member_required(login_url="/manage/login/")


@staff
def home(request):
    return render(request, "dashboard/home.html", {
        "n_sofas": Sofa.objects.count(), "n_materials": Material.objects.count(),
        "n_new": Enquiry.objects.filter(status=Enquiry.NEW).count(),
        "latest": Enquiry.objects.all()[:5]})


@method_decorator(staff, name="dispatch")
class CrudList(View):
    model, template, ctx = None, None, "items"

    def get(self, request):
        return render(request, self.template, {self.ctx: self.model.objects.all()})


@method_decorator(staff, name="dispatch")
class CrudEdit(View):
    model = form_class = template = None
    list_name = ""

    def get_obj(self, pk):
        return get_object_or_404(self.model, pk=pk) if pk else None

    def get(self, request, pk=None):
        obj = self.get_obj(pk)
        return render(request, self.template, {"form": self.form_class(instance=obj), "obj": obj})

    def post(self, request, pk=None):
        obj = self.get_obj(pk)
        form = self.form_class(request.POST, request.FILES, instance=obj)
        if form.is_valid():
            obj = form.save()
            self.after_save(request, obj)
            messages.success(request, "Saved.")
            return redirect(self.list_name)
        return render(request, self.template, {"form": form, "obj": obj})

    def after_save(self, request, obj):
        pass


SOFAS_PER_PAGE = 12


@method_decorator(staff, name="dispatch")
class SofaList(View):
    def get(self, request):
        qs = Sofa.objects.all()
        q = request.GET.get("q", "").strip()
        cat, show = request.GET.get("category", ""), request.GET.get("show", "")
        featured = request.GET.get("featured") == "1"
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(dimensions__icontains=q) | Q(description__icontains=q))
        if cat in dict(Sofa.CATEGORIES):
            qs = qs.filter(category=cat)
        else:
            cat = ""
        if show == "visible":
            qs = qs.filter(is_active=True)
        elif show == "hidden":
            qs = qs.filter(is_active=False)
        else:
            show = ""
        if featured:
            qs = qs.filter(is_featured=True)
        paginator = Paginator(qs, SOFAS_PER_PAGE)
        page = paginator.get_page(request.GET.get("page"))
        params = request.GET.copy()
        params.pop("page", None)
        return render(request, "dashboard/sofa_list.html", {
            "page": page, "q": q, "category": cat, "show": show, "featured": featured,
            "categories": Sofa.CATEGORIES, "total": paginator.count, "qs": params.urlencode(),
            "page_range": paginator.get_elided_page_range(page.number, on_each_side=1, on_ends=1)})


class SofaEdit(CrudEdit):
    model, form_class, template, list_name = Sofa, SofaForm, "dashboard/sofa_form.html", "d_sofas"

    def after_save(self, request, obj):
        for f in request.FILES.getlist("gallery"):
            SofaImage.objects.create(sofa=obj, image=fit_upload(f, 1600, 800))


class MaterialList(CrudList):
    model, template, ctx = Material, "dashboard/material_list.html", "materials"


class MaterialEdit(CrudEdit):
    model, form_class, template, list_name = Material, MaterialForm, "dashboard/material_form.html", "d_materials"


class BannerList(CrudList):
    model, template, ctx = Banner, "dashboard/banner_list.html", "banners"


class BannerEdit(CrudEdit):
    model, form_class, template, list_name = Banner, BannerForm, "dashboard/banner_form.html", "d_banners"


@staff
def delete(request, kind, pk):
    model = {"sofa": Sofa, "material": Material, "gallery": SofaImage, "enquiry": Enquiry, "banner": Banner}[kind]
    obj = get_object_or_404(model, pk=pk)
    back = {"sofa": "d_sofas", "material": "d_materials", "enquiry": "d_enquiries", "banner": "d_banners"}.get(kind)
    if request.method == "POST":
        if kind == "gallery":
            back, args = "d_sofa_edit", [obj.sofa_id]
        else:
            args = []
        obj.delete()
        messages.success(request, "Deleted.")
        return redirect(back, *args)
    return render(request, "dashboard/confirm_delete.html", {"obj": obj, "kind": kind})


PER_PAGE = 10


def _filtered(request):
    qs = Enquiry.objects.select_related("sofa", "material")
    q = request.GET.get("q", "").strip()
    st, ty = request.GET.get("status", ""), request.GET.get("type", "")
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(business_name__icontains=q) | Q(phone__icontains=q) |
                       Q(city__icontains=q) | Q(sofa__name__icontains=q) | Q(message__icontains=q))
    if st in dict(Enquiry.STATUSES):
        qs = qs.filter(status=st)
    else:
        st = ""
    if ty in dict(Enquiry.TYPES):
        qs = qs.filter(customer_type=ty)
    else:
        ty = ""
    return qs, q, st, ty


@staff
def enquiries(request):
    if request.method == "POST":
        e = Enquiry.objects.filter(pk=request.POST.get("id")).first()
        new = request.POST.get("status")
        ok = bool(e and new in dict(Enquiry.STATUSES))
        if ok:
            e.status = new
            e.save(update_fields=["status"])
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"ok": ok, "status": new, "label": dict(Enquiry.STATUSES).get(new, "")}, status=200 if ok else 400)
        nxt = request.POST.get("next", "")
        return redirect(nxt if nxt.startswith("/manage/enquiries/") else "d_enquiries")
    qs, q, st, ty = _filtered(request)
    paginator = Paginator(qs, PER_PAGE)
    page = paginator.get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    base = request.GET.copy()
    base.pop("page", None)
    base.pop("status", None)
    counts = {r["status"]: r["n"] for r in Enquiry.objects.values("status").annotate(n=Count("id"))}
    return render(request, "dashboard/enquiries.html", {
        "page": page, "q": q, "status": st, "type": ty, "statuses": Enquiry.STATUSES, "types": Enquiry.TYPES,
        "qs": params.urlencode(), "base_qs": base.urlencode(), "total": paginator.count,
        "counts": [(v, l, counts.get(v, 0)) for v, l in Enquiry.STATUSES], "all_count": sum(counts.values()),
        "page_range": paginator.get_elided_page_range(page.number, on_each_side=1, on_ends=1)})


@staff
def enquiry_detail(request, pk):
    e = get_object_or_404(Enquiry.objects.select_related("sofa", "material"), pk=pk)
    if request.method == "POST":
        if request.POST.get("status") in dict(Enquiry.STATUSES):
            e.status = request.POST["status"]
        e.admin_note = request.POST.get("admin_note", "").strip()
        e.save()
        messages.success(request, "Enquiry updated.")
        return redirect("d_enquiry", pk=e.pk)
    return render(request, "dashboard/enquiry_detail.html", {"e": e, "statuses": Enquiry.STATUSES})


def _safe(v):
    v = "" if v is None else str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


@staff
def enquiries_export(request):
    qs, _, _, _ = _filtered(request)
    resp = HttpResponse(content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = 'attachment; filename="woodsign-enquiries.csv"'
    resp.write("\ufeff")
    w = csv.writer(resp)
    w.writerow(["Received", "Status", "Type", "Name", "Business", "Phone", "Email", "City",
                "Sofa", "Material", "Quantity", "Message", "Admin note"])
    for e in qs:
        w.writerow([e.created.strftime("%Y-%m-%d %H:%M"), e.get_status_display(), e.get_customer_type_display(),
                    _safe(e.name), _safe(e.business_name), e.phone, _safe(e.email), _safe(e.city),
                    e.sofa or "", e.material or "", e.quantity or "", _safe(e.message), _safe(e.admin_note)])
    return resp


@staff
def settings_view(request):
    form = SettingsForm(request.POST or None, instance=SiteSettings.get())
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Settings saved.")
        return redirect("d_settings")
    return render(request, "dashboard/settings.html", {"form": form})
