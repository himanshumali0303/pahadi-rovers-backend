from django.db import models
from django.utils.text import slugify


class Room(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    short_description = models.TextField()
    long_description = models.TextField()
    max_guests = models.PositiveIntegerField(null=True, blank=True)
    bedrooms = models.PositiveIntegerField(null=True, blank=True)
    bathrooms = models.PositiveIntegerField(null=True, blank=True)
    bed_type = models.CharField(max_length=100, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    availability_text = models.CharField(max_length=255, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def _generate_unique_slug(self):
        # SlugField max_length defaults to 50, so keep the generated value
        # within that limit while still allowing a uniqueness suffix.
        base = slugify(self.name)[:50] or "room"
        base = base[:47]

        slug = base
        counter = 2

        while Room.objects.exclude(pk=self.pk).filter(slug=slug).exists():
            suffix = f"-{counter}"
            slug = f"{base[:50 - len(suffix)]}{suffix}"
            counter += 1

        return slug

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class RoomFacility(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="facilities")
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.room.name} - {self.name}"


class RoomImage(models.Model):
    
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="rooms/") 
    alt_text = models.CharField(max_length=255, blank=True)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.room.name} - Image"