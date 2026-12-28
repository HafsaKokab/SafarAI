from django.db import models
from django.contrib.auth.models import User
import uuid

class Destination(models.Model):
    TYPES = [("mountains","Mountains"),("cities","Cities"),("beaches","Beaches"),("historical","Historical")]
    BUDGETS = [("low","Low"),("medium","Medium"),("high","High")]
    name = models.CharField(max_length=100)
    region = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    dest_type = models.CharField(max_length=20, choices=TYPES)
    budget_level = models.CharField(max_length=20, choices=BUDGETS)
    best_season = models.CharField(max_length=100)
    description = models.TextField()
    best_time = models.CharField(max_length=100)
    cost_per_day = models.PositiveIntegerField()
    lat = models.FloatField()
    lon = models.FloatField()
    cover_image = models.URLField()

    def __str__(self): return self.name

class Photo(models.Model):
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE, related_name="photos")
    url = models.URLField(); alt = models.CharField(max_length=150)

class Attraction(models.Model):
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE, related_name="attractions")
    name = models.CharField(max_length=100); description = models.TextField()
    image = models.URLField(); lat = models.FloatField(); lon = models.FloatField()

class Activity(models.Model):
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE, related_name="activities")
    name = models.CharField(max_length=100); cost = models.PositiveIntegerField()

class SearchHistory(models.Model):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    session_key = models.CharField(max_length=64, blank=True)
    query = models.CharField(max_length=150, blank=True)
    filters = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    location = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    picture = models.ImageField(upload_to="profiles/", blank=True)

class Preference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    types = models.CharField(max_length=200, blank=True)
    budget_level = models.CharField(max_length=20, blank=True)
    style = models.CharField(max_length=100, blank=True)
    interests = models.CharField(max_length=200, blank=True)

class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE)
    class Meta: unique_together = ("user","destination")

class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE)
    note = models.TextField(blank=True)
    target_date = models.DateField(null=True, blank=True)
    class Meta: unique_together = ("user","destination")

class Trip(models.Model):
    TYPES = [("solo","Solo"),("family","Family"),("friends","Friends"),("couple","Couple")]
    STATUSES = [("draft","Draft"),("saved","Saved")]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE)
    title = models.CharField(max_length=150)
    start_date = models.DateField()
    days = models.PositiveIntegerField()
    budget = models.PositiveIntegerField()
    interests = models.CharField(max_length=250, blank=True)
    travel_type = models.CharField(max_length=20, choices=TYPES)
    status = models.CharField(max_length=20, choices=STATUSES, default="draft")
    share_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    ai_overview = models.TextField(blank=True)
    ai_travel_tips = models.JSONField(default=list, blank=True)
    ai_budget_breakdown = models.JSONField(default=dict, blank=True)

class Day(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="day_rows")
    number = models.PositiveIntegerField()
    title = models.CharField(max_length=150)
    class Meta: ordering = ("number",)

class Item(models.Model):
    SLOTS = [("morning","Morning"),("afternoon","Afternoon"),("evening","Evening")]
    day = models.ForeignKey(Day, on_delete=models.CASCADE, related_name="items")
    slot = models.CharField(max_length=20, choices=SLOTS)
    place = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    cost = models.PositiveIntegerField(default=0)
    lat = models.FloatField(null=True, blank=True)
    lon = models.FloatField(null=True, blank=True)

class BudgetEstimate(models.Model):
    trip = models.OneToOneField(Trip, on_delete=models.CASCADE)
    transport = models.PositiveIntegerField()
    accommodation = models.PositiveIntegerField()
    food = models.PositiveIntegerField()
    activities = models.PositiveIntegerField()
    total = models.PositiveIntegerField()
    within_budget = models.BooleanField(default=True)

class PackingItem(models.Model):
    CATEGORIES = [("clothing","Clothing"),("toiletries","Toiletries"),("documents","Documents"),("electronics","Electronics"),("weather gear","Weather gear"),("activity gear","Activity gear")]
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="packing_items")
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=30, choices=CATEGORIES)
    packed = models.BooleanField(default=False)
    custom = models.BooleanField(default=False)

class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE, related_name="reviews")
    rating = models.PositiveSmallIntegerField()
    comment = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: unique_together = ("user","destination")

class ChatMessage(models.Model):
    ROLES = [("user","User"),("assistant","Assistant")]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="chat_messages")
    role = models.CharField(max_length=10, choices=ROLES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ("created_at",)
