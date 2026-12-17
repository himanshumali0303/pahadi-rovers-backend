# Backend Owner Access and API Permissions

## Owner access

Management API writes require an authenticated Django user with
`is_superuser=True`, enforced by `api.permissions.OwnerOrReadOnly`. Safe HTTP
methods remain public for published content. `/admin/` uses a dedicated
`OwnerAdminSite` that requires an active staff superuser; it is not the default
staff-accessible Django Admin site.

Public self-registration is disabled. `POST /api/auth/register/` returns HTTP
403 and does not create an account. Existing users are not changed or deleted.
Login and JWT refresh remain available. No account is created automatically by
the application.

Before provisioning or changing an owner account, confirm the intended database
with the owner and deployment operator. The settings currently configure
PostgreSQL from `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT`; a
SQLite file in the project directory is not evidence that SQLite is active.
Do not run account-management commands against an unverified database. Use the
existing authorized owner account if one is confirmed; otherwise provision one
through the approved operational process, entering credentials interactively.
Do not create additional superusers as part of routine setup.

## Endpoint permission inventory

"Owner" below means a Django superuser. Public reads return active/published
records; inactive room, café, gallery, and testimonial records are hidden from
non-superusers. Unsafe methods are denied to anonymous users (401 under the
current JWT configuration) and ordinary authenticated users (403).

| Endpoint | Public methods | Owner-only methods | Notes |
|---|---|---|---|
| `/api/auth/register/` | None | None | `POST` is disabled for everyone with HTTP 403. |
| `/api/auth/login/` | `POST` | N/A | Existing username/password login contract and JWT response retained. |
| `/api/auth/refresh/` | Refresh-token exchange | N/A | SimpleJWT refresh endpoint retained. |
| `/api/rooms/` | `GET` active rooms | `POST` | Existing filters and bare-array response retained. |
| `/api/rooms/<slug>/` | `GET` active room | `PATCH`, `DELETE` | Owner may retrieve inactive rooms. Detail key remains a slug. |
| `/api/rooms/<room_id>/facilities/` | `GET` for active room | `POST` | Existing serializer/response retained. |
| `/api/rooms/<room_id>/facilities/<facility_id>/` | None | `PATCH`, `DELETE` | Owner-only facility management. |
| `/api/rooms/<room_id>/images/` | `GET` for active room | `POST` | Existing image upload serializer retained. |
| `/api/rooms/<room_id>/images/<image_id>/` | None | `PATCH`, `DELETE` | Owner-only room-image management. |
| `/api/cafe/categories/` | `GET` active categories | `POST` | Public nested item lists omit unavailable items. |
| `/api/cafe/categories/<category_id>/` | `GET` active category | `PATCH`, `DELETE` | Owner may see inactive category and nested items. |
| `/api/cafe/categories/<category_id>/items/` | `GET` available items of active category | `POST` | Existing list response retained. |
| `/api/cafe/categories/<category_id>/items/<item_id>/` | `GET` available item in active category | `PATCH`, `DELETE` | Inactive/unavailable records are hidden from public reads. |
| `/api/cafe/categories/<category_id>/items/<item_id>/images/` | `GET` for published item | `POST` | Mutations require owner. |
| `/api/cafe/categories/<category_id>/items/<item_id>/images/<image_id>/` | None | `PATCH`, `DELETE` | Mutations require owner. |
| `/api/cafe/items/<item_id>/images/` | `GET` for published item | `POST` | Flat alias retained. |
| `/api/cafe/items/<item_id>/images/<image_id>/` | None | `PATCH`, `DELETE` | Flat alias retained. |
| `/api/gallery/` | `GET` active images | `POST` | Upload/create is owner-only. |
| `/api/gallery/<id>/` | `GET` active image | `PATCH`, `DELETE` | Inactive detail is visible only to owner. |
| `/api/testimonials/` | `GET` active testimonials | `POST` | Testimonial creation is owner-managed and attributed to owner. |
| `/api/testimonials/<id>/` | `GET` active testimonial | `PATCH`, `DELETE` | Changes are owner-managed, not self-service. |

No booking, guest, billing, payment, or WhatsApp API is included in this phase.

## Django Admin content models

The owner Admin exposes:

- Rooms with inline facilities and images.
- Café categories with inline menu items; menu items also have an image inline.
- Gallery images.
- Testimonials, with related user search/display.

The custom Admin site intentionally registers no Django `User` or `Group`
screens, so it does not expose account or staff-group management. This phase
does not create a user, alter a password, remove users, or add staff roles.

## Frontend compatibility follow-up

The frontend registration screen still exists and submits `re_password`; the
backend's old registration serializer uses `password2`, but registration is now
disabled before payload validation. The frontend developer must hide/remove
that screen and coordinate its auth flow; frontend files were not changed here.

Public active room and café reads are now allowed without JWT so public browsing
can work. The frontend's room detail client sends a numeric ID while the Django
detail route expects a slug. Other existing gallery/testimonial payload-field
and upload-format mismatches are unchanged and need a separately coordinated
contract update.

## Deployment prerequisites not changed here

The Django settings currently contain a hardcoded development-style secret key.
The backend `.env` has database-variable names but no `DJANGO_SECRET_KEY`, and
no process-level `DJANGO_SECRET_KEY` was present during this source audit. The
settings are deliberately not changed to require a missing variable, and the
existing key is not rotated here. Before production, the operator must provision
a high-entropy `DJANGO_SECRET_KEY` through deployment secret management, plan a
controlled key rotation, and then switch settings to require that variable.
Rotation may invalidate existing JWTs and signed Django data; coordinate the
owner's re-login and any deployment impact.

`django-cors-headers` is installed but its middleware and allowed origins are
not configured. Add the middleware and exact approved frontend origins only
after the deployed origins are confirmed. Uploaded files use `MEDIA_ROOT` and
`/media/`; with `DEBUG=False`, a production web server or configured object
storage must serve them. Neither origins nor media hosting are changed here.

## Validation safety

Authorization tests have been added but not executed. The available Python
interpreter does not have Django REST Framework installed. In addition, the
checked-in settings target PostgreSQL and do not declare an isolated test
database; Django's test runner could create a test database using that
configured connection. Run the suite only in an approved environment with the
existing dependencies and an explicitly isolated test database/settings
configuration. No migrations were created or applied, and no database was
queried or changed.