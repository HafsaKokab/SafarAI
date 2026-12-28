# SafarAI - AI-Powered Pakistan Tourism and Travel Planning

![Django](https://img.shields.io/badge/Django-092E20?logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-4285F4?logo=google&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)

**SafarAI** is a Django-based tourism and travel planning web application focused on destinations across Pakistan. The project helps users discover destinations, compare travel options, maintain saved places and wishlists, create AI-assisted itineraries, track trip budgets, and prepare packing lists.

The application combines destination information stored in SQLite with live weather data from Open-Meteo and AI-generated itinerary and chat responses from Google Gemini. It is implemented as a complete, responsive web application with account management, trip planning, reviews, maps, weather forecasts, sharing, and PDF export.

## Table of Contents

- [Purpose](#purpose)
- [Implemented Features](#implemented-features)
- [Technology Stack](#technology-stack)
- [Project Folder Structure](#project-folder-structure)
- [Prerequisites](#prerequisites)
- [Windows Installation and Setup](#windows-installation-and-setup)
- [Gemini API Configuration](#gemini-api-configuration)
- [Database Setup](#database-setup)
- [Optional Demo Data](#optional-demo-data)
- [Running the Application](#running-the-application)
- [Application Modules](#application-modules)
- [Available Routes](#available-routes)
- [Screenshots](#screenshots)
- [Author](#author)

## Purpose

Planning a trip to Pakistan often involves checking many different sources for destination details, estimated costs, weather, attractions, daily schedules, and packing needs. SafarAI brings these activities into one web application:

- Discover destinations by name, category, budget, season, rating, and price.
- Review destination information, attractions, activities, reviews, forecasts, and maps.
- Save favourite destinations and maintain a separate wishlist with notes and target dates.
- Generate, edit, save, share, and export travel itineraries.
- Ask an AI travel assistant practical questions about Pakistan travel.
- Estimate budget categories and generate trip-specific packing checklists.

The project is an academic final-year application and is intended to demonstrate a full-stack Django implementation with database-backed accounts, user interactions, external APIs, and responsive frontend components.

## Implemented Features

### Destination Discovery

- Browse destinations seeded into the database.
- Search destinations by name.
- Filter by destination type: mountains, cities, beaches, and historical places.
- Filter by low, medium, or high budget level.
- Filter by season and minimum review rating.
- Sort by lowest daily cost or highest average rating.
- View recently searched terms for authenticated and anonymous sessions.
- Compare two destinations side by side.

### Destination Details

- View cover and additional destination images.
- Read regional, seasonal, cost, and destination information.
- Browse attractions and nearby activities.
- Submit or update a one-review-per-user-per-destination rating and comment.
- View destination coordinates on a Leaflet map.
- View Open-Meteo weather forecasts for the destination.
- Mark a destination as a favourite or add it to a wishlist.

### Account and Profile Management

- Sign up with a name, username, email, and password.
- Log in using an email address or username.
- Remember login sessions for an extended period or use a browser-session login.
- View account statistics, upcoming trips, and recently saved places.
- Update username, email, profile picture, location, phone, biography, travel preferences, interests, and password.
- Upload a profile image up to 3 MB.
- Log out with a POST request.

### AI Travel Planning

- Create trips for 1–14 days.
- Set a destination, start date, PKR budget, travel type, title, and interests.
- Generate a structured JSON itinerary through Google Gemini.
- Normalize and validate Gemini responses, including day count, activity slots, costs, tips, and budget values.
- Replace the trip's day and activity data with the generated itinerary.
- Regenerate an existing itinerary.
- Try fallback Gemini model names if the configured model is unavailable.
- Edit or delete itinerary days and add, edit, or delete individual activities.

### Trip Management

- View trips with upcoming, ongoing, and completed status.
- Search and sort trips in the client.
- Filter trips by travel status or saved/draft status.
- Mark plans as saved.
- Delete owned trips.
- Share read-only trip details using a UUID share token.
- Export trip details as a PDF with xhtml2pdf.
- View a trip budget chart and a destination map.

### Budget and Packing

- Calculate a local category budget for transport, accommodation, food, and activities.
- Increase estimates for family travel.
- Compare estimated totals against the user-entered budget.
- Generate AI-provided budget information when an itinerary is created.
- Automatically create a packing checklist based on trip duration, destination type, travel type, and available weather data.
- Check items as packed and view packing progress.
- Add custom packing items, delete custom items, and regenerate the checklist.

### AI Chat Assistant

- Open a logged-in chat assistant focused on Pakistani tourism.
- Store the latest 24 chat history entries when requesting a response.
- Persist chat messages for the current user.
- Clear the complete conversation.
- Format assistant responses containing headings, lists, links, bold text, code text, and URLs.
- Display clear API key, quota, timeout, authorization, and network errors.

### Interface and Supporting Features

- Responsive desktop and mobile navigation.
- Light and dark theme with preference saved in local storage.
- Mobile account sidebar.
- Chart.js budget charts.
- Leaflet and OpenStreetMap destination and trip maps.
- Django admin registrations for destinations and application data.
- Django management command for loading demo users and Pakistan destination data.
- Custom 404, 403, and 500-style error rendering.

## Technology Stack

| Area | Technology |
|---|---|
| Backend framework | Django |
| Programming language | Python |
| Database | SQLite |
| Authentication | Django authentication system |
| AI itinerary and chat | Google Gemini through `google-genai` |
| Environment variables | `python-dotenv` |
| Weather data | Open-Meteo HTTP API |
| HTTP requests | `requests` |
| PDF export | `xhtml2pdf` |
| Image handling | Pillow |
| Frontend | Django templates, HTML, CSS, JavaScript |
| Maps | Leaflet and OpenStreetMap |
| Charts | Chart.js |
| Fonts | Google Fonts |
| Demo assets | Unsplash image URLs and local static images |

The dependencies declared in `requirements.txt` are:

- `django`
- `requests`
- `xhtml2pdf`
- `Pillow`
- `google-genai`
- `python-dotenv`

Dependency versions are not pinned in `requirements.txt`.

## Project Folder Structure

The following structure reflects the project files while intentionally excluding the local `.env` file, SQLite database, cache files, and virtual environment.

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

Install the following on Windows:

- Python 3.10 or newer. Python 3.12 is suitable for the project.
- `pip`
- A working internet connection for Gemini, Open-Meteo, weather, maps, fonts, and external images
- A Google Gemini API key for AI itinerary and chatbot features

Git is optional unless the repository is being cloned.

## Windows Installation and Setup

### 1. Open the project directory

If the repository is already downloaded:

```powershell
cd "C:\path\to\SafarAI"
```

If using Git:

```powershell
git clone <repository-url>
cd SafarAI
```

The directory must contain `manage.py`, `requirements.txt`, `core/`, `smart_travel/`, `templates/`, and `static/`.

### 2. Create a virtual environment

From the project root:

```powershell
py -m venv venv
```

For a specific Python 3.12 installation:

```powershell
py -3.12 -m venv venv
```

### 3. Activate the virtual environment

PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Command Prompt:

```bat
venv\Scripts\activate.bat
```

After activation, the terminal prompt should begin with `(venv)`.

If PowerShell blocks script execution, allow activation only for the current PowerShell session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Gemini API Configuration

Create a file named `.env` in the project root, at the same level as `manage.py`.

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.0-flash
```

The environment variable names are read directly by `core/ai_client.py`:

- `GEMINI_API_KEY`
- `GEMINI_MODEL`

Both values are required for AI-generated trips and chatbot messages. The application loads the root `.env` file with `python-dotenv`.

Do not commit `.env` to source control. The supplied `.gitignore` already excludes `.env`.

An available Gemini model name should be used for `GEMINI_MODEL`. The application tries the configured model first and then attempts `gemini-3.5-flash-lite` and `gemini-2.0-flash` as fallback model names. Model availability can vary by account and API region.

Weather data does not require an API key. Open-Meteo responses are cached in Django's local in-memory cache for 30 minutes.

## Database Setup

Apply migrations:

```powershell
python manage.py migrate
```

Check for Django configuration issues:

```powershell
python manage.py check
```

Create an administrator account:

```powershell
python manage.py createsuperuser
```

The project uses SQLite by default. The database file is created at `db.sqlite3` in the project root.

Profile images are configured to be stored under the `media/` directory. That directory is created when a profile picture is uploaded.

## Optional Demo Data

Load the project's demo users, destinations, reviews, favourites, wishlist entries, and sample trips:

```powershell
python manage.py seed
```

The command creates or updates demo accounts:

| Purpose | Username | Password |
|---|---|---|
| Demo traveller | `demo` | `demo12345` |
| Other seeded traveller | `traveller` | `demo12345` |

These credentials are intended for local demonstration and development only. Change or remove seeded accounts before any real deployment.

The command seeds destinations including Hunza, Skardu, Naran, Murree, Lahore, Islamabad, Karachi Beaches, Gwadar, Mohenjo-daro, Taxila, Swat, and Neelum Valley.

## Running the Application

Start the Django development server:

```powershell
python manage.py runserver
```

Open:

- Application: `http://127.0.0.1:8000/`
- Django administration: `http://127.0.0.1:8000/admin/`

Deactivation of the virtual environment:

```powershell
deactivate
```

## Application Modules

### `core/models.py`

Defines the database schema:

- `Destination`, `Photo`, `Attraction`, and `Activity`
- `SearchHistory`
- `Profile` and `Preference`
- `Favorite` and `Wishlist`
- `Trip`, `Day`, `Item`, and `BudgetEstimate`
- `PackingItem`
- `Review`
- `ChatMessage`

Django's `User` model is used for authentication and ownership.

### `core/views.py`

Contains request handling for:

- Home, about, and destination exploration
- Registration and login
- Account dashboard and profile updates
- Favourites, wishlist, and reviews
- Gemini trip creation and regeneration
- Trip editing, saving, deletion, sharing, and PDF export
- Weather JSON responses
- Packing checklist management
- Persistent AI chat conversations

### `core/urls.py`

Defines application routes, including destination pages, account views, trip actions, API endpoints, sharing links, and packing operations.

### `core/services.py`

Provides local application services:

- Destination-based budget calculation
- 7-day Open-Meteo weather forecast retrieval
- In-memory weather caching
- Weather- and destination-aware packing item generation

### `core/ai_client.py`

Loads Gemini credentials and exposes:

- `ask_ai()` for travel chat responses
- `generate_trip_itinerary()` for structured itinerary generation
- `validate_ai_itinerary()` for response normalization and validation

AI responses are treated as estimates. The Gemini prompt explicitly requests practical estimates and instructs the model not to invent confirmed weather, road conditions, opening hours, or ticket prices.

### `smart_travel/settings.py`

Configures Django, SQLite, templates, static and media files, timezone, cache, authentication redirects, and the local development server.

The project uses Asia/Karachi timezone, local in-memory caching, and an SQLite database. Development settings currently use `DEBUG = True` and allow all hosts.

### `templates/`

Contains Django templates for the public pages, authentication, account dashboard, profile, destination discovery, trip planning, shared trip views, chatbot, and packing checklists.

The `base.html` template defines the shared header, footer, mobile navigation, theme scripts, Chart.js, and Leaflet loading.

### `static/css/style.css`

Contains the complete application stylesheet, including responsive layouts, cards, dark theme variables, trip views, account screens, forms, maps, reviews, and packing controls.

### `static/js/main.js`

Contains client-side behavior for:

- Theme switching
- Favourite and wishlist toggling
- Filter panels and saved-place tabs
- Profile previews
- Itinerary day and stop dialogs
- Trip search, status, and sorting
- Packing updates
- Chatbot message formatting and API calls
- Budget charts
- Destination comparison
- Leaflet maps
- Mobile account navigation

### `core/management/commands/seed.py`

Loads demonstration accounts and destination data. It uses `update_or_create` so repeated runs update the seeded records instead of creating duplicates for the same destination or account.

### `core/admin.py`

Registers major models with the Django administration interface. Destination, Trip, and Review provide customized list displays and search fields.

## Available Routes

| Route | Purpose |
|---|---|
| `/` | Home page |
| `/about/` | About page |
| `/explore/` | Destination search and filters |
| `/compare/` | Side-by-side destination comparison |
| `/destination/<id>/` | Destination detail, weather, map, and reviews |
| `/login/` | Login |
| `/signup/` | Registration |
| `/dashboard/` | Authenticated dashboard |
| `/profile/` | Profile and preference editing |
| `/saved/` | Favourites and wishlist |
| `/trips/` | Authenticated trip list |
| `/plan/` | Create a trip |
| `/trip/<id>/` | Trip detail |
| `/trip/<id>/edit/` | Edit a trip |
| `/trip/<id>/packing/` | Packing checklist |
| `/trip/<uuid>/shared/` | Public read-only shared trip |
| `/assistant/` | AI travel assistant |
| `/admin/` | Django administration |

Selected API endpoints are also available for favourites, wishlists, weather, trip actions, itinerary mutations, packing updates, chatbot messages, sharing, and PDF export.

## Screenshots

Application screenshots can be added here after capture:

```text
<!-- Add project screenshots in this section using local image paths. -->
```

Recommended screenshots:

- Home page
- Destination exploration and filters
- Destination detail with weather and map
- Trip planning form
- Generated trip itinerary
- Budget summary
- Packing checklist
- AI travel assistant
- Account dashboard
- Profile and saved places

No screenshots are currently stored in the repository by the project. Add image files under a suitable `screenshots/` directory before publishing them.

## Author

**Hafsa Kokab**

SafarAI – AI-Powered Pakistan Tourism and Travel Planning Web Application
