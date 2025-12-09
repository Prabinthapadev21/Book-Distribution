from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Volunteer(models.Model):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Book(models.Model):
    book_type = [('sponsored', 'Sponsored'), ('not sponsored', 'Not Sponsored')]
    title = models.CharField(max_length=255)
    language = models.CharField(max_length=50, default='Nepali')
    category = models.CharField(max_length=50, choices=book_type, default='not sponsored')
    total_stock = models.PositiveIntegerField(default=0)
    price = models.PositiveIntegerField(default=0)  # Price per book

    def __str__(self):
        return self.title

class Recipient(models.Model):
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Distribution(models.Model):
    volunteer = models.ForeignKey(Volunteer, on_delete=models.PROTECT, related_name='distributions')
    recipient = models.ForeignKey(Recipient, on_delete=models.PROTECT, related_name='distributions')
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name='distributions')
    quantity = models.PositiveIntegerField(default=1)
    note = models.TextField(blank=True, null=True)
    photo = models.ImageField(upload_to='distribution_photos/', blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.volunteer} → {self.recipient} ({self.quantity})"
    
class Profile(models.Model):
    ROLE_CHOICES = (
        ('volunteer', 'Volunteer'),
        ('recipient', 'Recipient'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user.username} ({self.role})"
    
# demo/models.py
class RecipientReport(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    books_received = models.PositiveIntegerField(default=0)
    books_distributed = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.recipient.username} report {self.date}"

