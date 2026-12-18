# Woodsign – sofa catalogue (Django + PostgreSQL + Tailwind + vanilla JS)

## Run locally
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                  # leave DB_NAME empty for SQLite, or fill PostgreSQL details
python manage.py migrate
python manage.py seed_catalog                         # loads the 16 sofas + 3 materials from the PDF
python manage.py createsuperuser                      # this is the admin login
python manage.py runserver
```
PostgreSQL: `createdb woodsign`, then set DB_NAME/DB_USER/DB_PASSWORD in `.env`.

## User side (no login, public)
| URL | Page |
|---|---|
| `/` | Home: hero, featured sofas, materials summary |
| `/sofas/` | All sofas, category filter, live search |
| `/sofas/<slug>/` | Sofa detail: photos, size, spec, material picker, enquiry form |
| `/materials/` | All materials |
| `/contact/` | Enquiry form and contact details |

## Admin side (login required, staff users only)
| URL | What admin does |
|---|---|
| `/manage/login/` | Login page |
| `/manage/` | Overview and counts |
| `/manage/sofas/` | Add, edit, delete sofas, upload main and gallery photos, hide/show, feature on home |
| `/manage/materials/` | Add, edit, delete materials. Every sofa is offered in every active material |
| `/manage/enquiries/` | Customer enquiries, mark done |
| `/manage/settings/` | Phone, WhatsApp, email, address, Instagram/Facebook/YouTube links |
| `/django-admin/` | Built-in Django admin (backup) |

## Before going live
- Set `DEBUG=0`, a real `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` in `.env`.
- `python manage.py collectstatic`, run with gunicorn, and serve `/media/` through nginx (uploaded photos).
- Tailwind is loaded from the CDN for speed. For production, switch to the Tailwind CLI build.
- Check the sizes in `catalog/management/commands/seed_catalog.py` against the client's drawings.
