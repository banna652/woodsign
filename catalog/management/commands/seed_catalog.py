from pathlib import Path
from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from catalog.models import Material, SiteSettings, Sofa

C, V, S = Sofa.CORNER, Sofa.CURVED, Sofa.SET
DATA = [
    ("Monza", C, "L-shape · 320 cm × 260 cm", None, "monza"),
    ("Elvora", C, "L-shape · 275 cm × 190 cm", 76, "elvora"),
    ("Avenza", V, "3-seater · 240 cm wide × 95 cm deep", 80, "avenza"),
    ("Olive Lux", C, "Corner set with ottoman · 410 cm × 265 cm", 71, "olive-lux"),
    ("Solstic", V, "3-seater 230 cm · 2-seater 170 cm", None, "solstic"),
    ("Helix", V, "Curved sectional · 231 cm × 290 cm", None, "helix"),
    ("Eclips", V, "Sofa 210 cm · two armchairs 85 cm each", 89, "eclips"),
    ("Spectra", C, "Corner · 310 cm × 230 cm", 71, "spectra"),
    ("Belvedre", S, "3-seater 230 cm · 2-seater 180 cm", None, "belvedre"),
    ("Monarch", C, "Corner · 300 cm × 210 cm", 77, "monarch"),
    ("Rio", S, "3-seater 220 cm · 2-seater 165 cm", 78, "rio"),
    ("Orbit", C, "Corner · 299 cm × 238 cm", 76, "orbit"),
    ("Majesta", S, "3-seater 228 cm · 2-seater 175 cm", 82, "majesta"),
    ("Terry", S, "3-seater 205 cm · 2-seater 150 cm", 76, "terry"),
    ("Diamond", S, "3-seater 175 cm · 2-seater 117 cm", 84, "diamond"),
    ("Emerald", S, "2-seater 176 cm · 3-seater 210 cm", 96, "emerald"),
]
MATERIALS = [
    ("Leather", "Genuine leather. Rich, long lasting and easy to care for."),
    ("Art Leather", "Leather-look finish at a lighter price. Wipes clean easily."),
    ("Fabric", "Soft woven and bouclé fabrics in many colours."),
]

class Command(BaseCommand):
    help = "Load the 16 sofas from the Woodsign PDF plus starter materials."

    def handle(self, *a, **kw):
        SiteSettings.get()
        for i, (n, d) in enumerate(MATERIALS):
            Material.objects.get_or_create(name=n, defaults={"description": d, "order": i})
        img_dir = Path(settings.BASE_DIR) / "seed_images"
        for i, (name, cat, dims, h, f) in enumerate(DATA):
            if Sofa.objects.filter(name=name).exists():
                continue
            s = Sofa(name=name, category=cat, dimensions=dims, height_cm=h, is_featured=i < 6)
            with open(img_dir / f"{f}.jpg", "rb") as fh:
                s.image.save(f"{f}.jpg", File(fh), save=False)
            s.save()
        self.stdout.write(self.style.SUCCESS("Catalog seeded."))
