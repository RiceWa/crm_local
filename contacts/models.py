from django.db import models

# Create your models here.

class Contact(models.Model):
    class status(models.TextChoices):
        LEAD = "lead", "Lead"
        CUSTOMER = "customer", "Customer"
        INACTIVE = "inactive", "Inactive"

    name = models.CharField(max_length=50)
    company = models.CharField(max_length=50, blank=True)
    email = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    status = models.CharField(max_length=20, choices=status.choices, default=status.LEAD)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name