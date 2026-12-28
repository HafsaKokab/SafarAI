import json
import os
import re
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


class AIItineraryError(Exception):
    pass

class AIChatError(Exception):
    pass


def ask_ai(message, history=None):
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "").strip()
    if not api_key:
        raise AIChatError("Gemini API key is missing.")
    if not model:
        raise AIChatError("Gemini model is missing.")

    system_prompt = """
You are the SmartTravel AI Assistant for tourism in Pakistan.
Answer travel questions clearly and practically. Focus on Pakistani destinations.
Consider stated budgets, interests and travel types. Give estimated PKR expenses and clearly label
information that needs verification. Never invent current weather, road conditions, opening hours or ticket prices.
Politely decline unrelated requests and redirect the conversation to Pakistan travel planning.
Keep answers concise, useful and friendly.
"""
    transcript = [system_prompt]
    for item in (history or [])[-12:]:
        role = "Traveler" if item.get("role") == "user" else "Assistant"
        transcript.append(f"{role}: {item.get('content', '').strip()}")
    transcript.append(f"Traveler: {message.strip()}")

    try:
        client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=60_000))
        response = None
        last_error = None
        for candidate in dict.fromkeys([model, "gemini-3.5-flash-lite", "gemini-2.0-flash"]):
            if not candidate:
                continue
            try:
                response = client.models.generate_content(
                    model=candidate,
                    contents="\n".join(transcript),
                    config=types.GenerateContentConfig(temperature=0.7),
                )
                break
            except Exception as exc:
                last_error = exc
                text = str(exc).lower()
                if "404" not in text and "not found" not in text and "not available" not in text:
                    raise
        if response is None:
            raise last_error or Exception("No Gemini model was available.")
        answer = getattr(response, "text", "").strip()
        if not answer:
            raise AIChatError("Gemini returned an empty response.")
        return answer
    except AIChatError:
        raise
    except Exception as exc:
        text = str(exc).lower()
        if "401" in text or "403" in text or "api key" in text:
            raise AIChatError("The Gemini API key is invalid or unauthorized.") from exc
        if "429" in text or "quota" in text or "resource exhausted" in text:
            raise AIChatError("Gemini quota exceeded. Please try again later.") from exc
        if "timeout" in text or "timed out" in text:
            raise AIChatError("Gemini timed out. Please try again.") from exc
        raise AIChatError("Gemini is unavailable or a network error occurred.") from exc


def generate_trip_itinerary(destination, days, budget, travel_date, travel_type, interests):
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "").strip()
    if not api_key:
        raise AIItineraryError("Gemini API key is missing. Please configure GEMINI_API_KEY.")
    if not model:
        raise AIItineraryError("Gemini model is missing. Please configure GEMINI_MODEL.")

    prompt = f"""
Create a Pakistani travel itinerary as valid JSON only. No markdown, no comments, no extra text.
Destination: {destination}
Country: Pakistan
Number of days: exactly {days}
Budget: PKR {budget}
Travel date: {travel_date}
Travel type: {travel_type}
Interests: {interests}

Use realistic locations and attractions in and around {destination}, Pakistan.
Return this exact JSON shape:
{{
  "title": "short personalized trip title",
  "overview": "3-4 short sentences",
  "days": [
    {{
      "number": 1,
      "title": "clear day title",
      "stops": [
        {{"slot": "morning", "place": "attraction name", "description": "brief useful description", "cost": 0, "lat": null, "lon": null}},
        {{"slot": "afternoon", "place": "attraction name", "description": "brief useful description", "cost": 0, "lat": null, "lon": null}},
        {{"slot": "evening", "place": "attraction name", "description": "brief useful description", "cost": 0, "lat": null, "lon": null}}
      ]
    }}
  ],
  "budget": {{
    "transport": 0,
    "accommodation": 0,
    "food": 0,
    "activities": 0,
    "total": 0,
    "within_budget": true
  }},
  "tips": ["practical tip", "safety tip"],
  "disclaimer": "Costs are estimates in PKR and may change."
}}
Every stop cost must be an integer PKR estimate. Do not include confirmed prices.
"""
    try:
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=60_000),
        )
        response = None
        fallback_models = [model, "gemini-3.5-flash-lite", "gemini-2.0-flash"]
        last_model_error = None
        for candidate in dict.fromkeys(fallback_models):
            if not candidate:
                continue
            try:
                response = client.models.generate_content(
                    model=candidate,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.7,
                        response_mime_type="application/json",
                    ),
                )
                break
            except Exception as exc:
                last_model_error = exc
                message = str(exc).lower()
                if "404" not in message and "not found" not in message and "not available" not in message:
                    raise
        if response is None:
            raise last_model_error or Exception("No Gemini model was available.")
        text = getattr(response, "text", None)
        if not text:
            raise AIItineraryError("Gemini returned an empty response.")
        text = text.strip()
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
        data = json.loads(text)
    except AIItineraryError:
        raise
    except json.JSONDecodeError as exc:
        raise AIItineraryError("Gemini returned an invalid itinerary format.") from exc
    except Exception as exc:
        message = str(exc).lower()
        if "401" in message or "403" in message or "api key" in message:
            raise AIItineraryError("The Gemini API key is invalid or unauthorized.") from exc
        if "429" in message or "quota" in message or "resource exhausted" in message:
            raise AIItineraryError("Gemini quota exceeded. Please try again later.") from exc
        if "timeout" in message or "timed out" in message:
            raise AIItineraryError("Gemini timed out. Please try again.") from exc
        raise AIItineraryError("Gemini is unavailable or a network error occurred.") from exc

    return validate_ai_itinerary(data, days, budget)


def validate_ai_itinerary(data, requested_days, budget):
    if not isinstance(data, dict):
        raise AIItineraryError("Gemini returned an invalid itinerary.")
    if not isinstance(data.get("days"), list) or len(data["days"]) != requested_days:
        raise AIItineraryError("Gemini did not generate the requested number of itinerary days.")

    normalized_days = []
    for index, day in enumerate(data["days"], 1):
        if not isinstance(day, dict):
            raise AIItineraryError("Gemini returned an incomplete itinerary day.")
        stops = day.get("stops")
        if not isinstance(stops, list):
            stops = []
        normalized_stops = []
        for stop in stops:
            if not isinstance(stop, dict):
                continue
            slot = str(stop.get("slot", "morning")).lower()
            if slot not in ("morning", "afternoon", "evening"):
                slot = "morning"
            try:
                cost = max(0, int(stop.get("cost", 0) or 0))
            except (TypeError, ValueError):
                cost = 0
            normalized_stops.append({
                "slot": slot,
                "place": str(stop.get("place", "Suggested stop")).strip() or "Suggested stop",
                "description": str(stop.get("description", "")).strip(),
                "cost": cost,
                "lat": stop.get("lat"),
                "lon": stop.get("lon"),
            })
        normalized_days.append({
            "number": index,
            "title": str(day.get("title", f"Day {index}")).strip() or f"Day {index}",
            "stops": normalized_stops,
        })

    budget_data = data.get("budget")
    if not isinstance(budget_data, dict):
        budget_data = {}
    normalized_budget = {}
    for key in ("transport", "accommodation", "food", "activities"):
        try:
            normalized_budget[key] = max(0, int(budget_data.get(key, 0) or 0))
        except (TypeError, ValueError):
            normalized_budget[key] = 0
    stop_total = sum(stop["cost"] for day in normalized_days for stop in day["stops"])
    normalized_budget["activities"] = normalized_budget["activities"] or stop_total
    normalized_budget["total"] = sum(normalized_budget[key] for key in ("transport", "accommodation", "food", "activities"))
    if normalized_budget["total"] == 0:
        normalized_budget["total"] = stop_total
    normalized_budget["within_budget"] = normalized_budget["total"] <= budget

    tips = data.get("tips")
    if not isinstance(tips, list):
        tips = []
    tips = [str(tip).strip() for tip in tips if str(tip).strip()]

    return {
        "title": str(data.get("title", "Personalized Pakistan Journey")).strip() or "Personalized Pakistan Journey",
        "overview": str(data.get("overview", "")).strip(),
        "days": normalized_days,
        "budget": normalized_budget,
        "tips": tips,
        "disclaimer": str(data.get("disclaimer", "Costs are estimates in PKR and may change.")),
    }
