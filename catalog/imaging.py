"""Server-side safety net: make sure an uploaded image has exactly the preset
size/ratio, even if the browser cropper did not run (old browser, JS error)."""
from io import BytesIO

from django.core.files.uploadedfile import InMemoryUploadedFile, UploadedFile
from PIL import Image, ImageOps


def fit_upload(f, w, h):
    """Return `f` untouched if it is already w x h, else a centre-cropped, resized JPEG."""
    if not isinstance(f, UploadedFile):  # skips empty and already-saved images
        return f
    try:
        f.seek(0)
        im = ImageOps.exif_transpose(Image.open(f))
    except Exception:
        return f
    if im.size == (w, h):
        f.seek(0)
        return f
    im = ImageOps.fit(im.convert("RGB"), (w, h), Image.LANCZOS)
    buf = BytesIO()
    im.save(buf, "JPEG", quality=86, optimize=True)
    name = (getattr(f, "name", "photo") or "photo").rsplit(".", 1)[0] + ".jpg"
    return InMemoryUploadedFile(buf, getattr(f, "field_name", None), name, "image/jpeg", buf.tell(), None)
