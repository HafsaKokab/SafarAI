from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import transaction
from django.db.models import Avg
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from datetime import date, timedelta
import json
from .models import *
from .services import calculate_budget, get_forecast, generate_items
from .ai_client import generate_trip_itinerary, ask_ai, AIItineraryError, AIChatError

def apply_ai_itinerary(trip, ai_data):
    trip.title = ai_data["title"]
    trip.ai_overview = ai_data["overview"]
    trip.ai_travel_tips = ai_data["tips"]
    trip.ai_budget_breakdown = ai_data["budget"]
    trip.save()
    trip.day_rows.all().delete()
    for day_data in ai_data["days"]:
        day = Day.objects.create(trip=trip, number=day_data["number"], title=day_data["title"])
        for stop in day_data["stops"]:
            lat = stop.get("lat")
            lon = stop.get("lon")
            try:
                lat = float(lat) if lat not in (None, "") else None
                lon = float(lon) if lon not in (None, "") else None
            except (TypeError, ValueError):
                lat = lon = None
            Item.objects.create(
                day=day,
                slot=stop["slot"],
                place=stop["place"],
                description=stop["description"],
                cost=stop["cost"],
                lat=lat,
                lon=lon,
            )
    ai_budget = ai_data["budget"]
    BudgetEstimate.objects.update_or_create(trip=trip, defaults={
        "transport": ai_budget["transport"],
        "accommodation": ai_budget["accommodation"],
        "food": ai_budget["food"],
        "activities": ai_budget["activities"],
        "total": ai_budget["total"],
        "within_budget": ai_budget["within_budget"],
    })

def error_page(request, exception=None):
    code = getattr(exception, "status_code", 404) if exception else 404
    return render(request, "base.html", {"error_code": code, "error_message":"This journey could not be found."}, status=code)

def home(request, about=False):
    popular = Destination.objects.all()[:6]
    return render(request, "home.html", {"about":about,"popular":popular})

def explore(request, compare=False):
    qs = Destination.objects.all().annotate(avg_rating=Avg("reviews__rating"))
    q=request.GET.get("q",""); dest_type=request.GET.get("type",""); budget=request.GET.get("budget","")
    season=request.GET.get("season",""); min_rating=request.GET.get("rating",""); sort=request.GET.get("sort","")
    if q: qs=qs.filter(name__icontains=q)
    if dest_type: qs=qs.filter(dest_type=dest_type)
    if budget: qs=qs.filter(budget_level=budget)
    if season: qs=qs.filter(best_season__icontains=season)
    if min_rating:
        qs=qs.filter(avg_rating__gte=float(min_rating))
    if sort=="price": qs=qs.order_by("cost_per_day")
    elif sort=="rating": qs=qs.order_by("-avg_rating")
    if q or request.GET:
        if request.user.is_authenticated:
            SearchHistory.objects.create(user=request.user, query=q, filters=request.GET.dict())
        else:
            if not request.session.session_key: request.session.create()
            SearchHistory.objects.create(session_key=request.session.session_key, query=q, filters=request.GET.dict())
    search_qs = SearchHistory.objects.filter(user=request.user).order_by("-created_at") if request.user.is_authenticated else SearchHistory.objects.filter(session_key=request.session.session_key).order_by("-created_at") if request.session.session_key else SearchHistory.objects.none()
    searches=[]
    seen=set()
    for search in search_qs:
        label=search.query.strip()
        if label and label not in seen:
            seen.add(label); searches.append(search)
        if len(searches)==5: break
    favorite_ids=set(Favorite.objects.filter(user=request.user).values_list("destination_id",flat=True)) if request.user.is_authenticated else set()
    return render(request,"explore.html",{"destinations":qs,"compare":compare,"searches":searches,"favorite_ids":favorite_ids})

def detail(request, pk, reviews=False):
    dest=get_object_or_404(Destination.objects.annotate(avg_rating=Avg("reviews__rating")),pk=pk)
    favorite=Favorite.objects.filter(user=request.user,destination=dest).exists() if request.user.is_authenticated else False
    wishlist=Wishlist.objects.filter(user=request.user,destination=dest).exists() if request.user.is_authenticated else False
    if request.method=="POST" and request.user.is_authenticated:
        comment=request.POST.get("comment","").strip(); rating=request.POST.get("rating")
        if comment and rating:
            Review.objects.update_or_create(user=request.user,destination=dest,defaults={"rating":int(rating),"comment":comment[:500]})
            messages.success(request,"Your review was saved.")
            return redirect("detail",pk=pk)
    weather=get_forecast(dest.lat,dest.lon)
    return render(request,"detail.html",{"destination":dest,"favorite":favorite,"wishlist":wishlist,"reviews":reviews,"weather":weather,"comparison_destinations":Destination.objects.exclude(pk=pk)})

def auth_view(request, mode="login"):
    errors={}
    next_url=request.GET.get("next") or request.POST.get("next")
    if request.method=="POST":
        if mode=="signup":
            name=request.POST.get("name","").strip(); email=request.POST.get("email","").strip().lower()
            username=request.POST.get("username","").strip()
            password=request.POST.get("password",""); confirm=request.POST.get("confirm","")
            if not name or not email or not password: errors["general"]="Please complete every required field."
            elif not username: errors["username"]="Please choose a username."
            elif User.objects.filter(username=username).exists(): errors["username"]="This username is already taken."
            elif User.objects.filter(email=email).exists(): errors["email"]="An account with this email already exists."
            elif password!=confirm: errors["confirm"]="Passwords do not match."
            elif len(password)<8: errors["password"]="Use at least 8 characters."
            else:
                user=User.objects.create_user(username=username,email=email,password=password,first_name=name)
                Profile.objects.create(user=user); Preference.objects.create(user=user)
                login(request,user); return redirect(next_url or "dashboard")
        else:
            email=request.POST.get("email","").strip().lower(); password=request.POST.get("password","")
            account=User.objects.filter(email__iexact=email).first() or User.objects.filter(username=email).first()
            user=authenticate(request,username=account.username,password=password) if account else None
            if user:
                login(request,user)
                if request.POST.get("remember"): request.session.set_expiry(1209600)
                else: request.session.set_expiry(0)
                return redirect(next_url or "dashboard")
            errors["general"]="Email or password is incorrect."
    return render(request,"auth.html",{"mode":mode,"errors":errors,"next_url":next_url})

@require_POST
def logout_view(request):
    logout(request)
    messages.success(request,"You have been logged out.")
    return redirect("login")

@login_required
def account(request, section="dashboard"):
    profile,_=Profile.objects.get_or_create(user=request.user)
    preference,_=Preference.objects.get_or_create(user=request.user)
    if request.method=="POST" and section=="profile":
        profile.location=request.POST.get("location",""); profile.bio=request.POST.get("bio",""); profile.phone=request.POST.get("phone","")
        new_username=request.POST.get("username","").strip()
        new_email=request.POST.get("email","").strip().lower()
        if new_username and new_username != request.user.username:
            if User.objects.filter(username=new_username).exclude(pk=request.user.pk).exists():
                messages.error(request,"This username is already taken.")
                return redirect("profile")
            request.user.username=new_username
        if new_email and new_email != request.user.email:
            if User.objects.filter(email__iexact=new_email).exclude(pk=request.user.pk).exists():
                messages.error(request,"This email is already in use.")
                return redirect("profile")
            request.user.email=new_email
        if "picture" in request.FILES:
            image=request.FILES["picture"]
            if getattr(image,"size",0)>3*1024*1024: messages.error(request,"Picture must be smaller than 3 MB.")
            else: profile.picture=image
        preference.types=request.POST.get("types",""); preference.budget_level=request.POST.get("budget_level","")
        preference.style=request.POST.get("style",""); preference.interests=request.POST.get("interests","")
        profile.save(); preference.save(); request.user.first_name=request.POST.get("name","").strip() or request.user.first_name
        request.user.save(); messages.success(request,"Profile updated.")
        new_password=request.POST.get("new_password","")
        if new_password:
            if len(new_password)<8:
                messages.error(request,"New password must be at least 8 characters.")
            elif request.user.check_password(request.POST.get("current_password","")):
                request.user.set_password(new_password); request.user.save()
                login(request,request.user)
                messages.success(request,"Profile and password updated.")
            else:
                messages.error(request,"Current password is incorrect.")
        return redirect("profile")
    favorites=Favorite.objects.filter(user=request.user).select_related("destination")
    wishlist=Wishlist.objects.filter(user=request.user).select_related("destination")
    trips=Trip.objects.filter(user=request.user).order_by("start_date")
    today=date.today()
    upcoming=trips.filter(start_date__gte=today)
    completed=trips.filter(start_date__lt=today)
    stats={"total":trips.count(),"upcoming":upcoming.count(),"completed":completed.count(),"saved":favorites.count()}
    packing_trip=trips.order_by("-start_date").first()
    saved_total=favorites.count()+wishlist.count()
    return render(request,"account.html",{"section":section,"profile":profile,"preference":preference,"favorites":favorites,"wishlist":wishlist,"saved_total":saved_total,"trips":trips,"upcoming":upcoming,"completed":completed,"stats":stats,"packing_trip":packing_trip})

@login_required
@require_POST
def favorite_toggle(request,pk):
    dest=get_object_or_404(Destination,pk=pk)
    obj=Favorite.objects.filter(user=request.user,destination=dest)
    if obj.exists(): obj.delete(); return JsonResponse({"saved":False})
    Favorite.objects.create(user=request.user,destination=dest); return JsonResponse({"saved":True})

@login_required
@require_POST
def wishlist_toggle(request,pk):
    dest=get_object_or_404(Destination,pk=pk)
    obj=Wishlist.objects.filter(user=request.user,destination=dest)
    if obj.exists(): obj.delete(); return JsonResponse({"saved":False})
    Wishlist.objects.create(user=request.user,destination=dest); return JsonResponse({"saved":True})

@login_required
@require_POST
def wishlist_update(request,pk):
    item=get_object_or_404(Wishlist,pk=pk,user=request.user)
    item.note=request.POST.get("note","")
    target=request.POST.get("target_date","")
    item.target_date=target or None
    item.save()
    messages.success(request,"Wishlist details updated.")
    return redirect("saved")

@login_required
def trips(request):
    all_trips=list(Trip.objects.filter(user=request.user).select_related("destination").order_by("start_date"))
    today=date.today()
    for trip in all_trips:
        trip.end_date=trip.start_date+timedelta(days=max(trip.days-1,0))
        trip.budget_display=f"{trip.budget:,}"
        if trip.start_date>today: trip.status_label="Upcoming"
        elif trip.end_date>=today: trip.status_label="Ongoing"
        else: trip.status_label="Completed"
    return render(request,"trip_detail.html",{"trips":all_trips,"trips_list":True})

@login_required
def chatbot(request):
    messages_history=ChatMessage.objects.filter(user=request.user).order_by("created_at")[:40]
    return render(request,"chatbot.html",{"chat_messages":messages_history})

@login_required
@require_POST
def chatbot_message(request):
    message=request.POST.get("message","").strip()
    if not message:
        return JsonResponse({"error":"Please enter a travel question."},status=400)
    if len(message)>1200:
        return JsonResponse({"error":"Please keep your question under 1,200 characters."},status=400)
    history=list(ChatMessage.objects.filter(user=request.user).order_by("created_at").values("role","content")[:24])
    try:
        answer=ask_ai(message,history)
        ChatMessage.objects.create(user=request.user,role="user",content=message)
        ChatMessage.objects.create(user=request.user,role="assistant",content=answer)
        return JsonResponse({"answer":answer})
    except AIChatError as exc:
        return JsonResponse({"error":str(exc)},status=503)

@login_required
@require_POST
def chatbot_clear(request):
    ChatMessage.objects.filter(user=request.user).delete()
    return JsonResponse({"cleared":True})

@login_required
def trip_form(request,pk=None):
    trip=get_object_or_404(Trip,pk=pk,user=request.user) if pk else None
    if request.method=="POST":
        try:
            dest=get_object_or_404(Destination,pk=request.POST.get("destination"))
            days=int(request.POST.get("days","1")); budget=int(request.POST.get("budget","0"))
            start=request.POST["start_date"]; travel=request.POST["travel_type"]
            if not 1<=days<=14 or budget<=0: raise ValueError("Enter 1–14 days and a budget above zero.")
            if start and date.fromisoformat(start)<date.today(): raise ValueError("Start date cannot be in the past.")
            with transaction.atomic():
                if trip:
                    trip.destination=dest; trip.title=request.POST.get("title") or f"{dest.name} Escape"; trip.start_date=start
                    trip.days=days; trip.budget=budget; trip.interests=request.POST.get("interests",""); trip.travel_type=travel; trip.save()
                    existing=trip.day_rows.count()
                    for n in range(1,days+1):
                        if n>existing: Day.objects.create(trip=trip,number=n,title=f"Day {n}")
                    for row in trip.day_rows.filter(number__gt=days): row.delete()
                    trip.days=days; trip.save()
                else:
                    trip=Trip.objects.create(user=request.user,destination=dest,title=request.POST.get("title") or f"{dest.name} Escape",
                        start_date=start,days=days,budget=budget,interests=request.POST.get("interests",""),travel_type=travel)
                    for n in range(1,days+1): Day.objects.create(trip=trip,number=n,title=f"Day {n}")
                estimate=calculate_budget(dest,days,budget,travel)
                BudgetEstimate.objects.update_or_create(trip=trip,defaults=estimate)
            ai_error = None
            try:
                ai_data = generate_trip_itinerary(
                    destination=dest.name,
                    days=days,
                    budget=budget,
                    travel_date=str(trip.start_date),
                    travel_type=travel.title(),
                    interests=trip.interests or "Nature",
                )
                apply_ai_itinerary(trip, ai_data)
            except AIItineraryError as exc:
                ai_error = str(exc)
                if ai_error:
                    messages.error(request, f"Trip created, but Gemini could not generate the itinerary: {ai_error}")
            if not ai_error:
                messages.success(request,"Gemini created your personalized itinerary.")
                return redirect("trip_detail",pk=trip.pk)
            return redirect("trip_detail",pk=trip.pk)
        except (ValueError,KeyError) as exc:
            messages.error(request,str(exc) or "Please check your trip details.")
    return render(request,"trip_form.html",{"trip":trip,"destinations":Destination.objects.all(),"selected":request.GET.get("destination")})

def _build_trip_detail_context(trip, estimate):
    today = date.today()
    end_date = trip.start_date + timedelta(days=max(trip.days - 1, 0))
    if trip.start_date > today:
        status_label = "Upcoming"
    elif end_date >= today:
        status_label = "Ongoing"
    else:
        status_label = "Completed"

    traveler_counts = {"solo": 1, "couple": 2}
    traveler_count = traveler_counts.get(trip.travel_type)
    if traveler_count == 1:
        travelers_display = "1 Traveler (Solo)"
    elif traveler_count == 2:
        travelers_display = "2 Travelers (Couple)"
    else:
        travelers_display = f"{trip.travel_type.title()} Group"

    day_rows = list(trip.day_rows.prefetch_related("items").all())
    planned = 0
    for day in day_rows:
        items = list(day.items.all())
        for item in items:
            item.cost_display = f"{item.cost:,}"
        day.day_date = trip.start_date + timedelta(days=max(day.number - 1, 0))
        day.morning_items = [item for item in items if item.slot == "morning"]
        day.afternoon_items = [item for item in items if item.slot == "afternoon"]
        day.evening_items = [item for item in items if item.slot == "evening"]
        day.day_cost = sum(item.cost for item in items)
        day.day_cost_display = f"{day.day_cost:,}"
        planned += day.day_cost

    other_expenses = None
    if isinstance(trip.ai_budget_breakdown, dict):
        raw_other = trip.ai_budget_breakdown.get("other") or trip.ai_budget_breakdown.get("other_expenses")
        try:
            other_val = int(raw_other)
            if other_val > 0:
                other_expenses = other_val
        except (TypeError, ValueError):
            other_expenses = None

    budget_rows = []
    if estimate:
        for label, amount, color in (
            ("Transportation", estimate.transport, "#E25B3E"),
            ("Accommodation", estimate.accommodation, "#60A5FA"),
            ("Food & Dining", estimate.food, "#2DD4BF"),
            ("Activities & Sightseeing", estimate.activities, "#F59E0B"),
        ):
            if amount is not None and amount > 0:
                budget_rows.append({"label": label, "amount": amount, "display": f"{amount:,}", "color": color})
        if other_expenses:
            budget_rows.append({"label": "Other Expenses", "amount": other_expenses, "display": f"{other_expenses:,}", "color": "#A78BFA"})

    total_estimated = estimate.total if estimate else None
    budget_per_person = None
    if traveler_count and (total_estimated or trip.budget):
        per_person_base = total_estimated if total_estimated else trip.budget
        budget_per_person = round(per_person_base / traveler_count)

    remaining = max(trip.budget - estimate.total, 0) if estimate else trip.budget
    over_budget = max(estimate.total - trip.budget, 0) if estimate else 0
    interests_list = [part.strip().title() for part in (trip.interests or "").split(",") if part.strip()]

    return {
        "end_date": end_date,
        "status_label": status_label,
        "travelers_display": travelers_display,
        "traveler_count": traveler_count,
        "day_rows": day_rows,
        "planned": planned,
        "planned_display": f"{planned:,}",
        "budget_display": f"{trip.budget:,}",
        "estimate_total_display": f"{estimate.total:,}" if estimate else None,
        "remaining": remaining,
        "remaining_display": f"{remaining:,}",
        "over_budget": over_budget,
        "over_budget_display": f"{over_budget:,}",
        "budget_per_person": budget_per_person,
        "budget_per_person_display": f"{budget_per_person:,}" if budget_per_person else None,
        "other_expenses": other_expenses,
        "budget_rows": budget_rows,
        "interests_list": interests_list,
    }

@login_required
def trip_detail(request,pk):
    trip=get_object_or_404(Trip.objects.select_related("destination"),pk=pk,user=request.user)
    estimate, _=BudgetEstimate.objects.get_or_create(trip=trip,defaults=calculate_budget(trip.destination,trip.days,trip.budget,trip.travel_type))
    forecast=get_forecast(trip.destination.lat,trip.destination.lon)
    ctx=_build_trip_detail_context(trip,estimate)
    ctx.update({"trip":trip,"estimate":estimate,"forecast":forecast,"attractions":trip.destination.attractions.all()})
    return render(request,"trip_detail.html",ctx)

def trip_shared(request,token):
    trip=get_object_or_404(Trip.objects.select_related("destination"),share_token=token)
    estimate=BudgetEstimate.objects.filter(trip=trip).first()
    ctx=_build_trip_detail_context(trip,estimate)
    ctx.update({"trip":trip,"estimate":estimate,"shared":True,"attractions":trip.destination.attractions.all()})
    return render(request,"trip_detail.html",ctx)

@login_required
@require_POST
def trip_regenerate(request,pk):
    trip=get_object_or_404(Trip,pk=pk,user=request.user)
    try:
        ai_data=generate_trip_itinerary(
            destination=trip.destination.name,
            days=trip.days,
            budget=trip.budget,
            travel_date=str(trip.start_date),
            travel_type=trip.travel_type.title(),
            interests=trip.interests or "Nature",
        )
        apply_ai_itinerary(trip,ai_data)
        messages.success(request,"Gemini regenerated your itinerary.")
    except AIItineraryError as exc:
        messages.error(request,str(exc))
    return redirect("trip_detail",pk=trip.pk)

@login_required
@require_POST
def trip_save(request,pk):
    trip=get_object_or_404(Trip,pk=pk,user=request.user); trip.status="saved"; trip.save()
    return JsonResponse({"saved":True})

@login_required
@require_POST
def trip_delete(request,pk):
    trip=get_object_or_404(Trip,pk=pk,user=request.user); trip.delete(); return JsonResponse({"deleted":True})

@login_required
@require_POST
def day_mutation(request,pk):
    trip=get_object_or_404(Trip,pk=pk,user=request.user)
    action=request.POST.get("action","")
    if action=="add":
        n=trip.day_rows.count()+1
        if n<=14: Day.objects.create(trip=trip,number=n,title=request.POST.get("title","Day"))
    elif action=="edit":
        day=get_object_or_404(Day,pk=request.POST.get("id"),trip=trip); day.title=request.POST.get("title",day.title); day.save()
    elif action=="delete":
        get_object_or_404(Day,pk=request.POST.get("id"),trip=trip).delete()
        for n,row in enumerate(trip.day_rows.order_by("number"),1): row.number=n; row.save()
    trip.days=trip.day_rows.count(); trip.save()
    estimate=calculate_budget(trip.destination,trip.days,trip.budget,trip.travel_type)
    BudgetEstimate.objects.update_or_create(trip=trip,defaults=estimate)
    return JsonResponse({"ok":True,"days":trip.days})

@login_required
@require_POST
def item_mutation(request,pk):
    trip=get_object_or_404(Trip,pk=pk,user=request.user)
    action=request.POST.get("action","")
    day=get_object_or_404(Day,pk=request.POST.get("day"),trip=trip)
    if action=="add": Item.objects.create(day=day,slot=request.POST.get("slot","morning"),place=request.POST.get("place",""),description=request.POST.get("description",""),cost=int(request.POST.get("cost",0) or 0),lat=request.POST.get("lat") or None,lon=request.POST.get("lon") or None)
    elif action=="edit":
        item=get_object_or_404(Item,pk=request.POST.get("id"),day__trip=trip)
        item.slot=request.POST.get("slot",item.slot); item.place=request.POST.get("place",item.place); item.description=request.POST.get("description",item.description); item.cost=int(request.POST.get("cost",0) or 0)
        item.save()
    elif action=="delete": get_object_or_404(Item,pk=request.POST.get("id"),day__trip=trip).delete()
    return JsonResponse({"ok":True})

def weather_json(request,pk):
    dest=get_object_or_404(Destination,pk=pk)
    forecast=get_forecast(dest.lat,dest.lon)
    return JsonResponse(forecast or {"error":"Weather is temporarily unavailable."},status=200 if forecast else 503)

@login_required
def packing(request,pk):
    trip=get_object_or_404(Trip,pk=pk,user=request.user)
    if not trip.packing_items.exists():
        forecast=get_forecast(trip.destination.lat,trip.destination.lon)
        for category,name in generate_items(trip,forecast):
            PackingItem.objects.create(trip=trip,name=name,category=category)
    items=trip.packing_items.all()
    packed=items.filter(packed=True).count()
    return render(request,"packing.html",{"trip":trip,"items":items,"packed":packed,"total":items.count(),"progress":round(packed/items.count()*100) if items.count() else 0})

@login_required
@require_POST
def packing_toggle(request,pk):
    item=get_object_or_404(PackingItem,pk=pk,trip__user=request.user); item.packed=not item.packed; item.save()
    items=item.trip.packing_items.all(); packed=items.filter(packed=True).count()
    return JsonResponse({"packed":item.packed,"progress":round(packed/items.count()*100)})

@login_required
@require_POST
def packing_mutation(request,pk):
    trip=get_object_or_404(Trip,pk=pk,user=request.user); action=request.POST.get("action")
    if action=="add":
        PackingItem.objects.create(trip=trip,name=request.POST.get("name",""),category=request.POST.get("category","clothing"),custom=True)
    elif action=="delete": get_object_or_404(PackingItem,pk=request.POST.get("id"),trip=trip).delete()
    return JsonResponse({"ok":True})

@login_required
@require_POST
def packing_regenerate(request,pk):
    trip=get_object_or_404(Trip,pk=pk,user=request.user); trip.packing_items.all().delete()
    forecast=get_forecast(trip.destination.lat,trip.destination.lon)
    for category,name in generate_items(trip,forecast): PackingItem.objects.create(trip=trip,name=name,category=category)
    return JsonResponse({"ok":True})

def trip_pdf(request,pk):
    trip=get_object_or_404(Trip,pk=pk)
    if request.user.is_authenticated and trip.user_id!=request.user.id:
        return HttpResponse("Forbidden",status=403)
    html=render(request,"trip_detail.html",{"trip":trip,"pdf":True,"shared":True}).content.decode()
    try:
        from xhtml2pdf import pisa
        response=HttpResponse(content_type="application/pdf"); response["Content-Disposition"]=f'attachment; filename="{trip.title}.pdf"'
        pisa.CreatePDF(html,dest=response)
        return response
    except Exception:
        messages.error(request,"PDF generation is temporarily unavailable.")
        return redirect("trip_detail",pk=pk)
