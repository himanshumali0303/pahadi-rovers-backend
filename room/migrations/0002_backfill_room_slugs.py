from django.db import migrations
from django.utils.text import slugify


def backfill_room_slugs(apps, schema_editor):
    """Give every existing room a unique, URL-friendly slug.

    New rooms get a slug from ``Room.save``; this only backfills rows that
    predate that behaviour. It is safe when there is nothing to do.
    """

    Room = apps.get_model("room", "Room")

    used = set(
        Room.objects.exclude(slug="").values_list("slug", flat=True)
    )

    for room in Room.objects.filter(slug="").order_by("pk"):
        base = slugify(room.name)[:50] or "room"
        base = base[:47]

        slug = base
        counter = 2

        while slug in used:
            suffix = f"-{counter}"
            slug = f"{base[:50 - len(suffix)]}{suffix}"
            counter += 1

        room.slug = slug
        room.save(update_fields=["slug"])
        used.add(slug)


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("room", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(backfill_room_slugs, noop),
    ]
