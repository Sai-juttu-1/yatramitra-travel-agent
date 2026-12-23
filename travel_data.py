
"""
YatraMitra lightweight synthetic travel data generator.

All travel data is fictional.
No large JSON database is generated or loaded.

Supports:
- 30 Indian cities
- 365 dynamic travel dates
- On-demand flights
- On-demand trains
- On-demand hotels
- On-demand weather
"""

import hashlib
import math
import random

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


# --------------------------------------------------
# 1. CITIES AND COORDINATES
# --------------------------------------------------

CITIES = {
    # Major cities
    "Delhi": (28.61, 77.21),
    "Mumbai": (19.08, 72.88),
    "Bengaluru": (12.97, 77.59),
    "Chennai": (13.08, 80.27),
    "Hyderabad": (17.39, 78.49),
    "Kolkata": (22.57, 88.36),
    "Pune": (18.52, 73.86),
    "Goa": (15.50, 73.83),
    "Kochi": (9.93, 76.27),
    "Jaipur": (26.91, 75.79),

    # Telangana
    "Warangal": (17.97, 79.59),
    "Karimnagar": (18.44, 79.13),
    "Nizamabad": (18.67, 78.10),
    "Khammam": (17.25, 80.15),

    # Andhra Pradesh
    "Vijayawada": (16.51, 80.65),
    "Visakhapatnam": (17.69, 83.22),
    "Tirupati": (13.63, 79.42),
    "Guntur": (16.30, 80.44),
    "Rajahmundry": (17.00, 81.78),
    "Kurnool": (15.83, 78.04),
    "Nellore": (14.44, 79.99),
    "Amaravati": (16.57, 80.36),

    # Other destinations
    "Ahmedabad": (23.02, 72.57),
    "Agra": (27.18, 78.01),
    "Varanasi": (25.32, 82.97),
    "Amritsar": (31.63, 74.87),
    "Udaipur": (24.58, 73.68),
    "Mysuru": (12.30, 76.65),
    "Rishikesh": (30.09, 78.27),
    "Bhubaneswar": (20.30, 85.82),
}


# --------------------------------------------------
# 2. DYNAMIC TRAVEL DATES
# --------------------------------------------------

today = datetime.now(
    ZoneInfo("Asia/Kolkata")
).date()

DATES = [
    (today + timedelta(days=i)).isoformat()
    for i in range(365)
]


# --------------------------------------------------
# 3. CONFIGURATION
# --------------------------------------------------

RAINY = {
    "Kochi": 45,
    "Chennai": 40,
    "Visakhapatnam": 25,
    "Mumbai": 20,
    "Goa": 20,
    "Bengaluru": 15,
}

ADJ = [
    "Royal",
    "Lotus",
    "Coastal",
    "Heritage",
    "Green",
    "Sunrise",
    "Palm",
    "Pearl",
    "Maple",
    "Saffron",
]

NOUN = [
    "Residency",
    "Inn",
    "Suites",
    "Palace",
    "Retreat",
    "Stay",
]

REVIEWS = [
    "Clean rooms and helpful staff.",
    "Good breakfast, slow lift.",
    "Great location near the market.",
    "Noisy at night but fair price.",
    "Lovely view, polite staff.",
    "Wi-Fi was patchy, rooms were fine.",
]


# --------------------------------------------------
# 4. DETERMINISTIC RANDOM GENERATOR
# --------------------------------------------------

def _rng(*parts):
    """
    Create a repeatable random generator.

    The same inputs always produce the same results.
    This allows records to be generated on demand
    without storing the complete database.
    """

    value = "|".join(str(part) for part in parts)

    digest = hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()

    seed = int(digest[:16], 16)

    return random.Random(seed)


# --------------------------------------------------
# 5. DISTANCE CALCULATION
# --------------------------------------------------

def km(origin, destination):
    """Calculate distance using the Haversine formula."""

    (lat1, lon1) = CITIES[origin]
    (lat2, lon2) = CITIES[destination]

    p1 = math.radians(lat1)
    p2 = math.radians(lat2)

    h = (
        math.sin((p2 - p1) / 2) ** 2
        + math.cos(p1)
        * math.cos(p2)
        * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    )

    return 2 * 6371 * math.asin(math.sqrt(h))


# --------------------------------------------------
# 6. DATE VALIDATION
# --------------------------------------------------

def _validate_date(date):
    if date not in DATES:
        raise ValueError(
            f"No synthetic data available for {date}. "
            f"Valid dates: {DATES[0]} to {DATES[-1]}"
        )


# --------------------------------------------------
# 7. FLIGHT GENERATION
# --------------------------------------------------

def flights_for_route(origin, destination, date):
    """
    Generate flights only for the requested route and date.

    Two fictional airlines are generated per route.
    """

    if origin not in CITIES:
        raise ValueError(f"Unknown origin city: {origin}")

    if destination not in CITIES:
        raise ValueError(f"Unknown destination city: {destination}")

    if origin == destination:
        return []

    _validate_date(date)

    distance = km(origin, destination)

    rng = _rng("flight", origin, destination, date)

    flights = []

    for airline in ["Nilgiri Air", "Ganga Jet"]:

        price = int(
            round(
                (
                    2200
                    + 3.1 * distance * rng.uniform(0.85, 1.3)
                ) / 50
            ) * 50
        )

        seats = (
            0
            if rng.random() < 0.12
            else rng.randint(2, 30)
        )

        flights.append({
            "id": _flight_id(origin, destination, date, airline),
            "airline": airline,
            "origin": origin,
            "destination": destination,
            "date": date,
            "depart": f"{rng.choice([6, 9, 13, 18, 21]):02d}:00",
            "price_pp": price,
            "seats": seats,
        })

    # Preserve the original planted demo conditions.

    demo_date = DATES[2]
    sold_out_date = DATES[3]
    price_demo_date = DATES[4]

    if (
        origin == "Pune"
        and destination == "Goa"
        and date == demo_date
    ):
        flights[0]["seats"] = 12

    if (
        origin == "Bengaluru"
        and destination == "Kochi"
        and date == sold_out_date
    ):
        for flight in flights:
            flight["seats"] = 0

    if (
        origin == "Mumbai"
        and destination == "Delhi"
        and date == price_demo_date
    ):
        flights[0]["price_pp"] = 5900
        flights[1]["price_pp"] = 6400

        for flight in flights:
            flight["seats"] = 9

    return flights


def _flight_id(origin, destination, date, airline):
    """Stable ID for an on-demand flight."""

    raw = f"{origin}|{destination}|{date}|{airline}"

    digest = hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()[:10].upper()

    return f"F-{digest}"


# --------------------------------------------------
# 8. TRAIN GENERATION
# --------------------------------------------------

def trains_for_route(origin, destination, date):
    """
    Generate trains only for the requested route and date.
    """

    if origin not in CITIES:
        raise ValueError(f"Unknown origin city: {origin}")

    if destination not in CITIES:
        raise ValueError(f"Unknown destination city: {destination}")

    if origin == destination:
        return []

    _validate_date(date)

    distance = km(origin, destination)

    # Original project rule: trains below 1800 km only.
    if distance >= 1800:
        return []

    rng = _rng("train", origin, destination, date)

    price = int(
        round(
            (
                250
                + 0.9 * distance * rng.uniform(0.9, 1.15)
            ) / 10
        ) * 10
    )

    train = {
        "id": _train_id(origin, destination, date),
        "name": f"{origin}-{destination} Express",
        "origin": origin,
        "destination": destination,
        "date": date,
        "class": "3A",
        "duration_h": round(distance * 1.25 / 55, 1),
        "price_pp": price,
        "seats": (
            0
            if rng.random() < 0.15
            else rng.randint(2, 40)
        ),
    }

    # Preserve the original planted demo conditions.

    sold_out_date = DATES[3]
    price_demo_date = DATES[4]

    if (
        origin == "Bengaluru"
        and destination == "Kochi"
        and date == sold_out_date
    ):
        train["seats"] = 20

    if (
        origin == "Mumbai"
        and destination == "Delhi"
        and date == price_demo_date
    ):
        train["seats"] = 20
        train["price_pp"] = 1750

    return [train]


def _train_id(origin, destination, date):
    """Stable ID for an on-demand train."""

    raw = f"{origin}|{destination}|{date}"

    digest = hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()[:10].upper()

    return f"T-{digest}"


# --------------------------------------------------
# 9. HOTEL GENERATION
# --------------------------------------------------

def _generate_hotels(city):
    """
    Generate six stable fictional hotels for one city.
    """

    if city not in CITIES:
        raise ValueError(f"Unknown city: {city}")

    rng = _rng("hotels", city)

    hotels = []

    for i in range(6):

        q = rng.uniform(0, 1)

        hotel = {
            "id": f"H-{city[:3].upper()}-{i}",
            "city": city,
            "name": f"{rng.choice(ADJ)} {rng.choice(NOUN)}",
            "price_per_night": int(
                round(
                    (1200 + 7800 * q ** 1.4) / 50
                ) * 50
            ),
            "rating": round(
                min(
                    4.9,
                    3.2 + 1.5 * q + rng.uniform(-0.2, 0.2),
                ),
                1,
            ),
            "review": rng.choice(REVIEWS),
            "full_dates": rng.sample(
                DATES,
                rng.randint(0, 2),
            ),
        }

        hotels.append(hotel)

    # Preserve original hotel demo conditions.

    if city == "Delhi":
        hotels[0].update(
            price_per_night=7500,
            rating=4.9,
            full_dates=[],
        )

        hotels[1].update(
            price_per_night=2400,
            rating=4.0,
            full_dates=[],
        )

        hotels[2].update(
            price_per_night=1800,
            rating=3.6,
            full_dates=[],
        )

    if city in ("Goa", "Kochi"):
        hotels[0]["full_dates"] = []
        hotels[1]["full_dates"] = []

    return hotels


def hotels_for_city(city, max_price_per_night, check_in):
    """
    Return hotels for one city, within the given price,
    and available on the requested check-in date.
    """

    _validate_date(check_in)

    hotels = _generate_hotels(city)

    return [
        hotel
        for hotel in hotels
        if (
            hotel["price_per_night"] <= max_price_per_night
            and check_in not in hotel["full_dates"]
        )
    ]


def hotels_for_city_by_id(hotel_id):
    """
    Find a hotel by its stable ID.

    Used by the booking tool.
    Only six hotels are generated per city.
    """

    for city in CITIES:
        hotels = _generate_hotels(city)

        for hotel in hotels:
            if hotel["id"] == hotel_id:
                return [hotel]

    return []


# --------------------------------------------------
# 10. WEATHER GENERATION
# --------------------------------------------------

def weather_for_city(city, date):
    """
    Generate weather for one city and one date.
    """

    if city not in CITIES:
        raise ValueError(f"Unknown city: {city}")

    _validate_date(date)

    rng = _rng("weather", city, date)

    rain = min(
        95,
        int(
            rng.uniform(0, 40)
            + RAINY.get(city, 5)
        ),
    )

    if city not in ("Delhi", "Jaipur", "Agra", "Amritsar"):
        high = int(rng.uniform(22, 30))
    else:
        high = int(rng.uniform(18, 24))

    return {
        "city": city,
        "date": date,
        "rain_prob_pct": rain,
        "high_c": high,
    }


# --------------------------------------------------
# 11. QUICK VALIDATION
# --------------------------------------------------

def validate():
    """Check the basic generated travel data."""

    print("=== YatraMitra lightweight data validation ===")

    print(f"Cities: {len(CITIES)}")
    print(f"Travel dates: {len(DATES)}")
    print(f"First date: {DATES[0]}")
    print(f"Last date: {DATES[-1]}")

    demo_date = DATES[2]
    sold_out_date = DATES[3]
    price_demo_date = DATES[4]

    # Flight demo
    demo_flights = flights_for_route(
        "Pune", "Goa", demo_date
    )

    assert any(
        f["seats"] > 0
        for f in demo_flights
    )

    # Sold-out flight demo
    sold_out = flights_for_route(
        "Bengaluru", "Kochi", sold_out_date
    )

    assert all(
        f["seats"] == 0
        for f in sold_out
    )

    # Train demo
    demo_trains = trains_for_route(
        "Bengaluru", "Kochi", sold_out_date
    )

    assert any(
        t["seats"] > 0
        for t in demo_trains
    )

    # Price demo
    price_flights = flights_for_route(
        "Mumbai", "Delhi", price_demo_date
    )

    assert [
        f["price_pp"] for f in price_flights
    ] == [5900, 6400]

    # Hotel demo
    delhi_hotels = _generate_hotels("Delhi")

    assert delhi_hotels[0]["price_per_night"] == 7500

    # Weather demo
    weather = weather_for_city(
        "Hyderabad", demo_date
    )

    assert "rain_prob_pct" in weather

    print("Flight demo: PASS")
    print("Sold-out flight demo: PASS")
    print("Train demo: PASS")
    print("Price demo: PASS")
    print("Hotel demo: PASS")
    print("Weather demo: PASS")

    print("All lightweight data checks passed.")


if __name__ == "__main__":
    validate()
