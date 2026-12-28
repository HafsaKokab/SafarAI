<h1 align="center">SafarAI</h1>

<p align="center"><strong>AI-Powered Tourism and Travel Planning for Pakistan</strong><br>
<em>Discover destinations. Plan smarter. Travel with confidence.</em></p>

<p align="center">
  <img src="https://img.shields.io/badge/Django-092E20?logo=django&logoColor=white" alt="Django">
  <img src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Google%20Gemini-4285F4?logo=google&logoColor=white" alt="Google Gemini">
  <img src="https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black" alt="JavaScript">
</p>

<p align="center">
  <img src="screenshots/home.png" alt="SafarAI home page" width="850">
</p>

**SafarAI** is a Django web application for discovering destinations and planning trips across Pakistan. Users can compare destinations, save favourites, generate AI-assisted itineraries, manage trip budgets and prepare packing lists from a single, responsive interface.

The application combines destination data stored in SQLite with live weather data from Open-Meteo and AI-generated itineraries and chat responses from Google Gemini.

## Highlights

- **AI itineraries:** day-by-day plans for 1 to 14 days, generated with Google Gemini.
- **Travel assistant:** a chat assistant focused on tourism in Pakistan.
- **Live weather and maps:** Open-Meteo forecasts with Leaflet maps.
- **Smart preparation:** budget estimates and automatic packing checklists.
- **Easy sharing:** public share links and PDF export.

## Screenshots

### Trip Dashboard

Manage, regenerate, export and share every trip from one screen.

<p align="center">
  <img src="screenshots/trip-details.png" alt="Trip Dashboard" width="850">
</p>

### Day-by-Day Itinerary

Morning, afternoon and evening plans with estimated costs.

<p align="center">
  <img src="screenshots/itinerary.png" alt="Day-by-Day Itinerary" width="850">
</p>

### Saved Places

Favourites and wishlist, neatly organised.

<p align="center">
  <img src="screenshots/saved-places.png" alt="Saved Places" width="850">
</p>

## Overview

Planning a trip in Pakistan often means consulting many sources for destination details, costs, weather, attractions, schedules and packing needs. SafarAI brings these together, enabling users to:

- Discover destinations by name, category, budget, season, rating and price.
- Review attractions, activities, user reviews, weather forecasts and maps.
- Save favourite destinations and maintain a wishlist with notes and target dates.
- Generate, edit, save, share and export travel itineraries.
- Ask an AI assistant practical questions about travel in Pakistan.
- Estimate trip budgets and generate tailored packing checklists.

SafarAI was developed as a final-year academic project to demonstrate a full-stack Django implementation with database-backed accounts, external API integration and responsive frontend components.

## Key Features

### Destination Discovery

- Search destinations by name.
- Filter by type (mountains, cities, beaches, historical places), budget level, season and minimum rating.
- Sort by lowest daily cost or highest average rating.
- View recent searches, for both signed-in and anonymous sessions.
- Compare two destinations side by side.

### Destination Details

- Image gallery with regional, seasonal and cost information.
- Attractions and nearby activities.
- Ratings and comments, limited to one review per user per destination.
- Interactive Leaflet map and Open-Meteo weather forecast.
- One-click favourite and wishlist actions.

### Accounts and Profiles

- Registration with name, username, email and password.
- Login by email or username, with an optional extended session.
- Dashboard showing account statistics, upcoming trips and recently saved places.
- Profile management, including contact details, biography, travel preferences, interests and password.
- Profile picture upload (maximum 3 MB).
- Secure logout via POST request.

### AI Trip Planning

- Create trips of 1 to 14 days with a destination, start date, budget (PKR), travel type, title and interests.
- Generate structured JSON itineraries with Google Gemini.
- Validate and normalise AI responses, including day count, activity slots, costs, tips and budget values.
- Regenerate itineraries, or add, edit and delete days and activities manually.
- Fall back to alternative Gemini models if the configured model is unavailable.

### Trip Management

- Track trips as upcoming, ongoing or completed.
- Search, sort and filter trips by travel status or saved/draft status.
- Share read-only trip pages through UUID-based links.
- Export trip details to PDF.
- View budget charts and trip maps.

### Budget and Packing

- Category-wise estimates for transport, accommodation, food and activities, adjusted upward for family travel.
- Comparison of estimated totals with the user's budget.
- AI-generated budget information with each itinerary.
- Automatic packing checklists based on duration, destination type, travel type and available weather data.
- Progress tracking, custom items and checklist regeneration.

### AI Travel Assistant

- Chat assistant for signed-in users, focused on tourism in Pakistan.
- Persistent conversation history, with the latest 24 entries provided as context.
- Formatted responses with headings, lists, links, bold text and code.
- Clear error messages for API key, quota, timeout, authorisation and network failures.
- Option to clear the conversation.

### Interface and Administration

- Responsive design for desktop and mobile, including a mobile account sidebar.
- Light and dark themes, with the preference saved locally.
- Django administration for destinations and application data.
- Management command for loading demo data.
- Custom error pages (404, 403 and 500-style).

## Technology Stack

| Area | Technology |
|---|---|
| Language | Python |
| Backend | Django |
| Database | SQLite |
| Authentication | Django authentication system |
| AI | Google Gemini via `google-genai` |
| Weather | Open-Meteo API |
| HTTP client | `requests` |
| Configuration | `python-dotenv` |
| PDF export | `xhtml2pdf` |
| Image processing | Pillow |
| Frontend | Django templates, HTML, CSS, JavaScript |
| Maps | Leaflet with OpenStreetMap |
| Charts | Chart.js |
| Design assets | Google Fonts, Unsplash image URLs, local images |

Dependencies are listed in `requirements.txt`. Versions are not currently pinned.

## Project Structure

Local files such as `.env`, the SQLite database, caches and the virtual environment are omitted.

```text
SafarAI/
|-- manage.py
|-- requirements.txt
|-- .gitignore
|-- README.md
|-- core/
|   |-- __init__.py
|   |-- admin.py
|   |-- ai_client.py
|   |-- apps.py
|   |-- models.py
|   |-- services.py
|   |-- urls.py
|   |-- views.py
|   |-- management/
|   |   `-- commands/
|   |       `-- seed.py
|   `-- migrations/
|       |-- 0001_initial.py
|       |-- 0002_trip_ai_budget_breakdown_trip_ai_overview_and_more.py
|       |-- 0003_chatmessage.py
|       `-- __init__.py
|-- smart_travel/
|   |-- __init__.py
|   |-- asgi.py
|   |-- settings.py
|   |-- urls.py
|   `-- wsgi.py
|-- static/
|   |-- css/
|   |   `-- style.css
|   |-- js/
|   |   `-- main.js
|   `-- images/
|       |-- hero-smarttravel.jpg
|       |-- login-cliffside.png
|       `-- mediterranean-cliffside.png
`-- templates/
    |-- account.html
    |-- auth.html
    |-- base.html
    |-- chatbot.html
    |-- detail.html
    |-- explore.html
    |-- home.html
    |-- packing.html
    |-- trip_detail.html
    |-- trip_form.html
    `-- partials/
        `-- sidebar.html
```

## Prerequisites

- Python 3.10 or newer (3.12 is suitable)
- `pip`
- An internet connection (Gemini, weather, maps, fonts and external images)
- A Google Gemini API key
- Git (only if cloning the repository)

## Installation (Windows)

### 1. Get the project

```powershell
git clone <repository-url>
cd SafarAI
```

If you already have the files, open the folder containing `manage.py`.

### 2. Create a virtual environment

```powershell
py -m venv venv
```

To use Python 3.12 specifically, run `py -3.12 -m venv venv`.

### 3. Activate the environment

PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Command Prompt:

```bat
venv\Scripts\activate.bat
```

If PowerShell blocks the script, allow it for the current session only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root, next to `manage.py`:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Both variables are required for AI trip generation and chat. They are loaded with `python-dotenv` and read by `core/ai_client.py`.

The application tries the configured model first, then `gemini-3.5-flash-lite` and `gemini-2.0-flash` as fallbacks. Model availability varies by account and region.

> **Security:** Never commit `.env` to source control. The included `.gitignore` already excludes it.

Open-Meteo requires no API key. Weather responses are cached in memory for 30 minutes.

## Database Setup

```powershell
python manage.py migrate
python manage.py check
python manage.py createsuperuser
```

The SQLite database is created as `db.sqlite3` in the project root. Uploaded profile pictures are stored in `media/`.

## Demo Data

```powershell
python manage.py seed
```

This loads demo users, destinations, reviews, favourites, wishlist entries and sample trips. Destinations include Hunza, Skardu, Naran, Murree, Lahore, Islamabad, Karachi Beaches, Gwadar, Mohenjo-daro, Taxila, Swat and Neelum Valley.

| Account | Username | Password |
|---|---|---|
| Demo traveller | `demo` | `demo12345` |
| Second traveller | `traveller` | `demo12345` |

The command uses `update_or_create`, so running it again updates records instead of duplicating them.

> **Warning:** These credentials are for local development only. Change or remove them before any deployment.

## Running the Application

```powershell
python manage.py runserver
```

- Application: `http://127.0.0.1:8000/`
- Administration: `http://127.0.0.1:8000/admin/`

Run `deactivate` to leave the virtual environment.

## Architecture

| Component | Responsibility |
|---|---|
| `core/models.py` | Data models: `Destination`, `Photo`, `Attraction`, `Activity`, `SearchHistory`, `Profile`, `Preference`, `Favorite`, `Wishlist`, `Trip`, `Day`, `Item`, `BudgetEstimate`, `PackingItem`, `Review`, `ChatMessage` |
| `core/views.py` | Request handling for pages, accounts, trips, reviews, weather, packing and chat |
| `core/urls.py` | Application routes |
| `core/services.py` | Budget calculation, 7-day weather forecast, caching and packing list generation |
| `core/ai_client.py` | `ask_ai()`, `generate_trip_itinerary()` and `validate_ai_itinerary()` |
| `core/admin.py` | Admin registrations, with custom lists and search for `Destination`, `Trip` and `Review` |
| `core/management/commands/seed.py` | Demo data loader |
| `smart_travel/settings.py` | Project configuration (Asia/Karachi timezone, SQLite, local memory cache) |
| `templates/` | Page templates; `base.html` provides the shared layout |
| `static/css/style.css` | Styling, responsive layouts and dark theme |
| `static/js/main.js` | Theme switching, filters, dialogs, chat, charts, maps and other interactions |

Django's built-in `User` model handles authentication and ownership. The Gemini prompt asks for practical estimates and instructs the model not to invent confirmed weather, road conditions, opening hours or ticket prices. All AI output should be treated as an estimate.

> **Note:** The current settings use `DEBUG = True` and allow all hosts. Harden these before deploying to production.

## Routes

| Route | Purpose |
|---|---|
| `/` | Home |
| `/about/` | About |
| `/explore/` | Destination search and filters |
| `/compare/` | Destination comparison |
| `/destination/<id>/` | Destination details |
| `/login/` | Login |
| `/signup/` | Registration |
| `/dashboard/` | User dashboard |
| `/profile/` | Profile and preferences |
| `/saved/` | Favourites and wishlist |
| `/trips/` | Trip list |
| `/plan/` | Create a trip |
| `/trip/<id>/` | Trip details |
| `/trip/<id>/edit/` | Edit trip |
| `/trip/<id>/packing/` | Packing checklist |
| `/trip/<uuid>/shared/` | Public read-only trip |
| `/assistant/` | AI travel assistant |
| `/admin/` | Django administration |

Additional API endpoints support favourites, wishlists, weather, trip and itinerary actions, packing, chat, sharing and PDF export.

## Author

**Hafsa Kokab**
Final-year academic project
