import requests
from django.core.cache import cache

def calculate_budget(destination, days, budget, travel_type):
    base = destination.cost_per_day * days
    split = {"low": (30,30,25,15), "medium": (25,35,20,20), "high": (20,45,20,15)}[destination.budget_level]
    parts = [round(base*p/100) for p in split]
    if travel_type == "family":
        parts = [round(p*1.6) for p in parts]
    total = sum(parts)
    return dict(transport=parts[0], accommodation=parts[1], food=parts[2], activities=parts[3], total=total, within_budget=total <= budget)

def get_forecast(lat, lon):
    key = f"forecast:{lat}:{lon}"
    cached = cache.get(key)
    if cached:
        return cached
    try:
        r = requests.get("https://api.open-meteo.com/v1/forecast", params={
            "latitude": lat, "longitude": lon, "current":"temperature_2m,wind_speed_10m,weather_code",
            "daily":"temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code",
            "timezone":"auto", "forecast_days":7
        }, timeout=6)
        r.raise_for_status()
        data = r.json()
        labels = {0:"Clear",1:"Mostly clear",2:"Partly cloudy",3:"Overcast",45:"Fog",51:"Light drizzle",61:"Light rain",63:"Rain",65:"Heavy rain",71:"Snow",80:"Rain showers",95:"Thunderstorm"}
        daily = []
        for i, date in enumerate(data["daily"]["time"]):
            code = data["daily"]["weather_code"][i]
            daily.append({"date":date, "max":data["daily"]["temperature_2m_max"][i], "min":data["daily"]["temperature_2m_min"][i],
                          "rain":data["daily"]["precipitation_probability_max"][i], "code":code,
                          "label":labels.get(code,"Mixed weather"), "icon":"☀" if code in (0,1) else "☁"})
        result = {"current":{"temp":data["current"]["temperature_2m"], "wind":data["current"]["wind_speed_10m"], "code":data["current"]["weather_code"]},
                  "daily":daily}
        cache.set(key, result, 1800)
        return result
    except requests.RequestException:
        return None

def generate_items(trip, forecast=None):
    dest = trip.destination
    items = [
        ("documents","ID card"),("electronics","Charger"),("toiletries","Medicines"),
    ]
    for i in range(trip.days):
        items += [("clothing","Day outfit"),("clothing","Comfortable underwear")]
    items += [("electronics","Power bank"),("clothing","Sleepwear")]
    if forecast:
        mins = [d["min"] for d in forecast["daily"]]
        rain = max(d["rain"] for d in forecast["daily"])
        maxs = [d["max"] for d in forecast["daily"]]
        if min(mins) < 15: items += [("weather gear","Warm jacket"),("weather gear","Warm socks")]
        if rain > 40: items += [("weather gear","Umbrella"),("weather gear","Raincoat")]
        if max(maxs) > 28: items += [("weather gear","Sunscreen"),("weather gear","Sunglasses")]
    type_items = {
        "mountains":[("activity gear","Hiking shoes"),("weather gear","Warm jacket")],
        "beaches":[("clothing","Swimwear"),("clothing","Sandals")],
        "cities":[("activity gear","Walking shoes")],
        "historical":[("weather gear","Hat"),("activity gear","Comfortable shoes")],
    }
    items += type_items.get(dest.dest_type, [])
    if trip.travel_type == "family": items += [("clothing","Family essentials"),("toiletries","Child medicines")]
    return items
