from django.db import models
from django.contrib.auth.models import User


class Testimonial(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="testimonials"
    )
    message = models.TextField()
    rating = models.PositiveIntegerField(default=5)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username
