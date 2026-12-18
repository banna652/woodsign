from django.contrib.auth import views as auth
from django.urls import path
from . import views as v

urlpatterns = [
    path("login/", auth.LoginView.as_view(template_name="registration/login.html", redirect_authenticated_user=True), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("", v.home, name="d_home"),
    path("sofas/", v.SofaList.as_view(), name="d_sofas"),
    path("sofas/new/", v.SofaEdit.as_view(), name="d_sofa_new"),
    path("sofas/<int:pk>/", v.SofaEdit.as_view(), name="d_sofa_edit"),
    path("materials/", v.MaterialList.as_view(), name="d_materials"),
    path("materials/new/", v.MaterialEdit.as_view(), name="d_material_new"),
    path("materials/<int:pk>/", v.MaterialEdit.as_view(), name="d_material_edit"),
    path("banners/", v.BannerList.as_view(), name="d_banners"),
    path("banners/new/", v.BannerEdit.as_view(), name="d_banner_new"),
    path("banners/<int:pk>/", v.BannerEdit.as_view(), name="d_banner_edit"),
    path("enquiries/", v.enquiries, name="d_enquiries"),
    path("enquiries/export/", v.enquiries_export, name="d_enquiries_export"),
    path("enquiries/<int:pk>/", v.enquiry_detail, name="d_enquiry"),
    path("settings/", v.settings_view, name="d_settings"),
    path("delete/<str:kind>/<int:pk>/", v.delete, name="d_delete"),
]
