from django.contrib import admin
from .models import *

@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display=("name","region","country","dest_type","budget_level","cost_per_day")
    search_fields=("name","region","country")

@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display=("title","user","destination","start_date","days","status")
    search_fields=("title","user__username","destination__name")

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display=("destination","user","rating","created_at")
    search_fields=("destination__name","user__username","comment")

for model in (Photo,Attraction,Activity,SearchHistory,Profile,Preference,Favorite,Wishlist,Day,Item,BudgetEstimate,PackingItem,ChatMessage):
    admin.site.register(model)
