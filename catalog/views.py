from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from .forms import EnquiryForm
from .models import Banner, Material, Sofa


def _handle_enquiry(request, form, back, ok_msg):
    """Save a valid enquiry. Returns JSON for AJAX, a redirect for normal posts, None if invalid (normal post)."""
    ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"
    if form.is_valid():
        if not form.cleaned_data.get("website"):
            form.save()
        if ajax:
            return JsonResponse({"ok": True, "message": ok_msg})
        messages.success(request, ok_msg)
        return redirect(back)
    if ajax:
        errs = {k: v[0]["message"] for k, v in form.errors.get_json_data().items()}
        return JsonResponse({"ok": False, "errors": errs}, status=400)
    return None


def home(request):
    sofas = Sofa.objects.filter(is_active=True)
    slides = [b.image.url for b in Banner.objects.filter(is_active=True)[:8]]
    if not slides:
        slides = [x.image.url for x in sofas[:5]]
    featured = sofas.filter(is_featured=True)[:9] or sofas[:9]
    featured = list(featured)
    shapes = []
    for key, label in Sofa.CATEGORIES:
        group = sofas.filter(category=key)
        first = group.first()
        if first:
            shapes.append({"key": key, "label": label, "sofa": first, "count": group.count()})
    return render(request, "site/home.html", {
        "slides": slides, "featured": featured,
        "spotlights": featured[:3], "rest": featured[3:],
        "shapes": shapes, "total": sofas.count(),
        "more": list(sofas.exclude(pk__in=[f.pk for f in featured]).order_by("-created")[:8]),
        "materials": Material.objects.filter(is_active=True)})


def sofa_list(request):
    sofas = Sofa.objects.filter(is_active=True).order_by("name")
    cat = request.GET.get("c", "")
    if cat in dict(Sofa.CATEGORIES):
        sofas = sofas.filter(category=cat)
    return render(request, "site/sofa_list.html", {
        "sofas": sofas, "cat": cat, "categories": Sofa.CATEGORIES})


def sofa_detail(request, slug):
    sofa = get_object_or_404(Sofa, slug=slug, is_active=True)
    materials = Material.objects.filter(is_active=True)
    form = EnquiryForm(request.POST or None, initial={"sofa": sofa})
    if request.method == "POST":
        resp = _handle_enquiry(request, form, sofa.get_absolute_url(),
                               "Thank you. Our team will contact you shortly about your enquiry.")
        if resp:
            return resp
    related = Sofa.objects.filter(is_active=True, category=sofa.category).exclude(pk=sofa.pk)[:3]
    return render(request, "site/sofa_detail.html", {
        "sofa": sofa, "materials": materials, "form": form, "related": related})


def material_list(request):
    return render(request, "site/materials.html", {
        "materials": Material.objects.filter(is_active=True)})


def contact(request):
    form = EnquiryForm(request.POST or None)
    if request.method == "POST":
        resp = _handle_enquiry(request, form, "contact", "Thank you. Our team will contact you shortly.")
        if resp:
            return resp
    return render(request, "site/contact.html", {"form": form})


def not_found(request, exception=None):
    """Branded 404 page with a few sofas to keep the visitor browsing."""
    sofas = Sofa.objects.filter(is_active=True).order_by("-is_featured", "name")[:3]
    return render(request, "404.html", {"sofas": sofas}, status=404)
