import io
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from .models import Enquiry, Material, Sofa


def img(name="t.jpg"):
    b = io.BytesIO(); Image.new("RGB", (40, 30), "brown").save(b, "JPEG")
    return SimpleUploadedFile(name, b.getvalue(), content_type="image/jpeg")


@override_settings(MEDIA_ROOT="/tmp/ws_test_media", STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
class SiteTests(TestCase):
    def setUp(self):
        Material.objects.create(name="Leather")
        self.s = Sofa.objects.create(name="Test Sofa", dimensions="200 cm", image=img(), is_featured=True)
        self.admin = get_user_model().objects.create_superuser("a", "a@a.com", "pw12345678")

    def test_public_pages(self):
        for u in ["/", "/sofas/", "/sofas/?c=corner", f"/sofas/{self.s.slug}/", "/materials/", "/contact/"]:
            self.assertEqual(self.client.get(u).status_code, 200, u)

    def test_name_on_photo(self):
        tag = 'class="name-tag"'
        for u in ["/", "/sofas/", f"/sofas/{self.s.slug}/"]:
            self.assertContains(self.client.get(u), tag, msg_prefix=u)
        self.s.show_name = False; self.s.save()
        for u in ["/", "/sofas/", f"/sofas/{self.s.slug}/"]:
            self.assertNotContains(self.client.get(u), tag, msg_prefix=u)

    def test_custom_404(self):
        r = self.client.get("/no-such-page")
        self.assertEqual(r.status_code, 404)
        self.assertContains(r, "Page not found", status_code=404)

    def test_custom_404_even_in_debug(self):
        with self.settings(DEBUG=True):
            for u in ["/jj", "/sofas/no-such-sofa/"]:
                r = self.client.get(u)
                self.assertContains(r, "Page not found", status_code=404, msg_prefix=u)
                self.assertNotContains(r, "Django tried these URL patterns", status_code=404, msg_prefix=u)

    def test_connect_menu(self):
        from .models import SiteSettings
        self.assertNotContains(self.client.get("/"), 'id="connect-btn"')
        st = SiteSettings.get()
        st.instagram = "https://instagram.com/woodsign"; st.whatsapp = "919999999999"; st.email = "hi@woodsign.in"; st.save()
        r = self.client.get("/")
        for needle in ['id="connect-btn"', "https://instagram.com/woodsign", "https://wa.me/919999999999", "mailto:hi@woodsign.in"]:
            self.assertContains(r, needle)

    def test_visit_us_from_address(self):
        from .models import SiteSettings
        self.assertNotContains(self.client.get("/"), "Visit us")
        st = SiteSettings.get()
        st.address = "R SQUARE INTERIORS\n075920 05000\nhttps://maps.app.goo.gl/abc123"
        st.save()
        self.assertEqual(st.address_lines, ["R SQUARE INTERIORS", "075920 05000"])
        self.assertEqual(st.map_url, "https://maps.app.goo.gl/abc123")
        r = self.client.get("/")
        self.assertContains(r, "Visit us")
        self.assertContains(r, 'href="https://maps.app.goo.gl/abc123"')
        st.address = "Kozhikode, Kerala"; st.save()
        self.assertIn("google.com/maps/search", st.map_url)

    def test_whatsapp_number_with_plus_and_spaces(self):
        from .models import SiteSettings
        st = SiteSettings.get(); st.whatsapp = "+91 97477 78892"; st.phone = "+91 97450 14000"; st.save()
        r = self.client.get("/")
        self.assertContains(r, 'href="https://wa.me/919747778892"')
        self.assertNotContains(r, "wa.me/+")
        self.assertContains(r, 'href="tel:+919745014000"')

    def test_enquiry(self):
        r = self.client.post(f"/sofas/{self.s.slug}/", {"name": "A", "phone": "98765 43210", "sofa": self.s.pk,
                                                       "material": Material.objects.first().pk})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Enquiry.objects.count(), 1)

    def test_dashboard_needs_login(self):
        for u in ["/manage/", "/manage/sofas/", "/manage/materials/", "/manage/enquiries/", "/manage/settings/"]:
            r = self.client.get(u)
            self.assertEqual(r.status_code, 302); self.assertIn("/manage/login/", r["Location"])

    def test_admin_flow(self):
        self.client.login(username="a", password="pw12345678")
        for u in ["/manage/", "/manage/sofas/", "/manage/sofas/new/", f"/manage/sofas/{self.s.pk}/",
                  "/manage/materials/", "/manage/materials/new/", "/manage/enquiries/", "/manage/settings/"]:
            self.assertEqual(self.client.get(u).status_code, 200, u)
        r = self.client.post("/manage/sofas/new/", {"name": "New", "category": "set", "dimensions": "1 cm",
            "structure": "x", "comfort": "y", "image": img(), "gallery": [img("g1.jpg"), img("g2.jpg")], "is_active": "on"})
        self.assertEqual(r.status_code, 302)
        n = Sofa.objects.get(name="New"); self.assertEqual(n.gallery.count(), 2)
        r = self.client.post("/manage/materials/new/", {"name": "Velvet", "order": 5, "is_active": "on"})
        self.assertEqual(r.status_code, 302); self.assertTrue(Material.objects.filter(name="Velvet").exists())
        self.assertEqual(self.client.post(f"/manage/delete/sofa/{n.pk}/").status_code, 302)
        self.assertEqual(self.client.post("/manage/logout/").status_code, 302)

    def test_banners(self):
        self.client.login(username="a", password="pw12345678")
        self.assertEqual(self.client.get("/manage/banners/").status_code, 200)
        self.assertEqual(self.client.get("/manage/banners/new/").status_code, 200)
        r = self.client.post("/manage/banners/new/", {"image": img("b.jpg"), "order": 1, "is_active": "on"})
        self.assertEqual(r.status_code, 302)
        h = self.client.get("/").content.decode()
        self.assertIn("banners/", h); self.assertNotIn("hero-prev", h)
        from .models import Banner
        self.assertEqual(self.client.get("/manage/banners/").status_code, 200)
        self.assertEqual(self.client.post(f"/manage/delete/banner/{Banner.objects.first().pk}/").status_code, 302)

    def test_enquiry_validation(self):
        url = f"/sofas/{self.s.slug}/"
        r = self.client.post(url, {"name": "", "phone": ""})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Please enter your name."); self.assertContains(r, "phone number we can call")
        r = self.client.post(url, {"name": "A", "phone": "abc"})
        self.assertContains(r, "valid phone number")
        r = self.client.post(url, {"name": "A", "phone": "9876543210", "customer_type": "shop"})
        self.assertContains(r, "shop or company name")
        self.assertEqual(Enquiry.objects.count(), 0)
        r = self.client.post(url, {"name": "Bot", "phone": "9876543210", "website": "spam.com"})
        self.assertEqual(r.status_code, 302); self.assertEqual(Enquiry.objects.count(), 0)

    def test_shop_enquiry_saved(self):
        r = self.client.post("/contact/", {"customer_type": "shop", "name": "Ravi", "business_name": "Ravi Furniture",
            "phone": "+91 98765 43210", "city": "Kochi", "quantity": "12", "sofa": self.s.pk})
        self.assertEqual(r.status_code, 302)
        e = Enquiry.objects.get(); self.assertEqual((e.business_name, e.quantity, e.status), ("Ravi Furniture", 12, "new"))
        self.assertEqual(e.wa_number, "919876543210")

    def test_admin_enquiries(self):
        for i in range(25):
            Enquiry.objects.create(name=f"Cust{i}", phone="9876543210", customer_type="shop" if i % 2 else "retail",
                                   business_name="Shop" if i % 2 else "", city="Kochi" if i < 5 else "Calicut")
        self.client.login(username="a", password="pw12345678")
        r = self.client.get("/manage/enquiries/"); self.assertEqual(r.content.decode().count("data-enq="), 10)
        self.assertContains(r, "Next")
        self.assertEqual(self.client.get("/manage/enquiries/?page=3").content.decode().count("data-enq="), 5)
        self.assertEqual(self.client.get("/manage/enquiries/?q=Kochi").content.decode().count("data-enq="), 5)
        self.assertEqual(self.client.get("/manage/enquiries/?type=shop&page=2").content.decode().count("data-enq="), 2)
        e = Enquiry.objects.first()
        r = self.client.post("/manage/enquiries/", {"id": e.pk, "status": "quoted", "next": "/manage/enquiries/?page=2"})
        self.assertEqual(r.status_code, 302); self.assertEqual(r["Location"], "/manage/enquiries/?page=2")
        e.refresh_from_db(); self.assertEqual(e.status, "quoted")
        self.assertEqual(self.client.post("/manage/enquiries/", {"id": e.pk, "status": "new", "next": "//evil.com"})["Location"], "/manage/enquiries/")
        self.assertEqual(self.client.get(f"/manage/enquiries/{e.pk}/").status_code, 200)
        r = self.client.post(f"/manage/enquiries/{e.pk}/", {"status": "closed", "admin_note": "Quoted 12 sets"})
        e.refresh_from_db(); self.assertEqual((e.status, e.admin_note), ("closed", "Quoted 12 sets"))
        r = self.client.get("/manage/enquiries/export/?q=Kochi")
        self.assertEqual(r["Content-Type"].split(";")[0], "text/csv"); self.assertEqual(r.content.decode().count("\n"), 6)
        self.assertEqual(self.client.get("/manage/").status_code, 200)

    def test_enquiry_ajax(self):
        url = f"/sofas/{self.s.slug}/"
        h = {"HTTP_X_REQUESTED_WITH": "XMLHttpRequest"}
        r = self.client.post(url, {"name": "", "phone": "123"}, **h)
        self.assertEqual(r.status_code, 400)
        j = r.json(); self.assertFalse(j["ok"]); self.assertIn("name", j["errors"]); self.assertIn("phone", j["errors"])
        r = self.client.post(url, {"name": "Ann", "phone": "9876543210", "sofa": self.s.pk}, **h)
        self.assertEqual(r.status_code, 200); self.assertTrue(r.json()["ok"]); self.assertEqual(Enquiry.objects.count(), 1)
        r = self.client.post("/contact/", {"name": "Bob", "phone": "9876543210"}, **h)
        self.assertTrue(r.json()["ok"])

    def test_sofa_filters(self):
        for i in range(14):
            Sofa.objects.create(name=f"Extra{i}", dimensions="1 cm", image=img(f"e{i}.jpg"), category="corner" if i < 3 else "curved",
                                is_active=i != 0)
        self.client.login(username="a", password="pw12345678")
        n = lambda q: self.client.get("/manage/sofas/" + q).content.decode().count("data-sofa=")
        self.assertEqual(n(""), 12); self.assertEqual(n("?page=2"), 3)
        self.assertEqual(n("?q=Extra1"), 5)
        self.assertEqual(n("?category=corner"), 3)
        self.assertEqual(n("?show=hidden"), 1)
        self.assertEqual(n("?featured=1"), 1)
        self.assertEqual(n("?q=zzz"), 0)

    def test_status_ajax(self):
        e = Enquiry.objects.create(name="X", phone="9876543210")
        self.client.login(username="a", password="pw12345678")
        r = self.client.post("/manage/enquiries/", {"id": e.pk, "status": "contacted"}, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(r.json(), {"ok": True, "status": "contacted", "label": "Contacted"})
        r = self.client.post("/manage/enquiries/", {"id": e.pk, "status": "bogus"}, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertEqual(r.status_code, 400)

    def test_crop_attrs_present(self):
        self.client.login(username="a", password="pw12345678")
        self.assertContains(self.client.get("/manage/banners/new/"), 'data-w="1920"')
        self.assertContains(self.client.get("/manage/sofas/new/"), 'data-w="1600"')
        self.assertContains(self.client.get("/manage/materials/new/"), 'data-w="800"')
