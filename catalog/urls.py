from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("sofas/", views.sofa_list, name="sofa_list"),
    path("sofas/<slug:slug>/", views.sofa_detail, name="sofa_detail"),
    path("materials/", views.material_list, name="materials"),
    path("contact/", views.contact, name="contact"),
]
