
"""Generates data/travel.json: a fictional Indian travel market (YatraMitra).
All data is synthetic. Random seed: 2026.

Run:
    uv run python travel_data.py
"""

import json
import math
import pathlib
import random
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "data" / "travel.json"


# --------------------------------------------------
# 1. INDIAN CITIES AND THEIR COORDINATES
# --------------------------------------------------

CITIES = {
    # Existing major cities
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

    # Telangana cities
    "Warangal": (17.97, 79.59),
    "Karimnagar": (18.44, 79.13),
    "Nizamabad": (18.67, 78.10),
    "Khammam": (17.25, 80.15),

    # Andhra Pradesh cities
    "Vijayawada": (16.51, 80.65),
    "Visakhapatnam": (17.69, 83.22),
    "Tirupati": (13.63, 79.42),
    "Guntur": (16.30, 80.44),
    "Rajahmundry": (17.00, 81.78),
    "Kurnool": (15.83, 78.04),
    "Nellore": (14.44, 79.99),
    "Amaravati": (16.57, 80.36),

    # Other popular Indian destinations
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

today = datetime.now(ZoneInfo("Asia/Kolkata")).date()

# Today plus the next 364 days
DATES = [
    (today + timedelta(days=i)).isoformat()
    for i in range(365)
]


# --------------------------------------------------
# 3. SYNTHETIC MARKET CONFIGURATION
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
# 4. DISTANCE CALCULATION
# --------------------------------------------------

def km(a, b):
    """Calculate distance between two cities using Haversine formula."""

    (la1, lo1), (la2, lo2) = CITIES[a], CITIES[b]

    p1 = math.radians(la1)
    p2 = math.radians(la2)

    h = (
        math.sin((p2 - p1) / 2) ** 2
        + math.cos(p1)
        * math.cos(p2)
        * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    )

    return 2 * 6371 * math.asin(math.sqrt(h))


# --------------------------------------------------
# 5. GENERATE SYNTHETIC TRAVEL DATA
# --------------------------------------------------

def build():

    r = random.Random(2026)

    flights = []
    trains = []
    hotels = []
    weather = []

    # ----------------------------------------------
    # Generate flights and trains
    # ----------------------------------------------

    for origin in CITIES:

        for destination in CITIES:

            if origin == destination:
                continue

            distance = km(origin, destination)

            for date in DATES:

                # Generate two fictional airlines
                for airline in ["Nilgiri Air", "Ganga Jet"]:

                    price = int(
                        round(
                            (
                                2200
                                + 3.1 * distance * r.uniform(0.85, 1.3)
                            ) / 50
                        ) * 50
                    )

                    seats = (
                        0
                        if r.random() < 0.12
                        else r.randint(2, 30)
                    )

                    flights.append({
                        "id": f"F{len(flights):05d}",
                        "airline": airline,
                        "origin": origin,
                        "destination": destination,
                        "date": date,
                        "depart": f"{r.choice([6, 9, 13, 18, 21]):02d}:00",
                        "price_pp": price,
                        "seats": seats,
                    })

                # Generate trains for routes below 1800 km
                if distance < 1800:

                    price = int(
                        round(
                            (
                                250
                                + 0.9 * distance * r.uniform(0.9, 1.15)
                            ) / 10
                        ) * 10
                    )

                    trains.append({
                        "id": f"T{len(trains):05d}",
                        "name": f"{origin}-{destination} Express",
                        "origin": origin,
                        "destination": destination,
                        "date": date,
                        "class": "3A",
                        "duration_h": round(
                            distance * 1.25 / 55, 1
                        ),
                        "price_pp": price,
                        "seats": (
                            0
                            if r.random() < 0.15
                            else r.randint(2, 40)
                        ),
                    })

    # ----------------------------------------------
    # Generate hotels and weather
    # ----------------------------------------------

    for city in CITIES:

        # Six fictional hotels per city
        for i in range(6):

            q = r.uniform(0, 1)

            hotels.append({
                "id": f"H-{city[:3].upper()}-{i}",
                "city": city,
                "name": f"{r.choice(ADJ)} {r.choice(NOUN)}",
                "price_per_night": int(
                    round(
                        (1200 + 7800 * q ** 1.4) / 50
                    ) * 50
                ),
                "rating": round(
                    min(
                        4.9,
                        3.2 + 1.5 * q + r.uniform(-0.2, 0.2)
                    ),
                    1,
                ),
                "review": r.choice(REVIEWS),
                "full_dates": r.sample(
                    DATES,
                    r.randint(0, 2),
                ),
            })

        # Daily synthetic weather
        for date in DATES:

            weather.append({
                "city": city,
                "date": date,
                "rain_prob_pct": min(
                    95,
                    int(
                        r.uniform(0, 40)
                        + RAINY.get(city, 5)
                    ),
                ),
                "high_c": int(
                    r.uniform(22, 30)
                    if city not in ("Delhi", "Jaipur", "Agra", "Amritsar")
                    else r.uniform(18, 24)
                ),
            })

    # ----------------------------------------------
    # Create the database dictionary
    # ----------------------------------------------

    db = {
        "cities": sorted(CITIES),
        "dates": DATES,
        "flights": flights,
        "trains": trains,
        "hotels": hotels,
        "weather": weather,
    }

    # ----------------------------------------------
    # 6. PLANTED DEMO CONDITIONS
    # ----------------------------------------------

    # These dates move forward automatically.
    demo_date = DATES[2]
    sold_out_date = DATES[3]
    price_demo_date = DATES[4]

    # Flight demo conditions
    for flight in flights:

        if (
            flight["origin"] == "Bengaluru"
            and flight["destination"] == "Kochi"
            and flight["date"] == sold_out_date
        ):
            flight["seats"] = 0

        if (
            flight["origin"] == "Pune"
            and flight["destination"] == "Goa"
            and flight["date"] == demo_date
            and flight["airline"] == "Nilgiri Air"
        ):
            flight["seats"] = 12

        if (
            flight["origin"] == "Mumbai"
            and flight["destination"] == "Delhi"
            and flight["date"] == price_demo_date
        ):
            flight["price_pp"] = (
                5900
                if flight["airline"] == "Nilgiri Air"
                else 6400
            )
            flight["seats"] = 9

    # Train demo conditions
    for train in trains:

        if (
            train["origin"] == "Bengaluru"
            and train["destination"] == "Kochi"
            and train["date"] == sold_out_date
        ):
            train["seats"] = 20

        if (
            train["origin"] == "Mumbai"
            and train["destination"] == "Delhi"
            and train["date"] == price_demo_date
        ):
            train["seats"] = 20
            train["price_pp"] = 1750

    # Hotel demo conditions
    for hotel in hotels:

        if hotel["id"] == "H-DEL-0":
            hotel.update(
                price_per_night=7500,
                rating=4.9,
                full_dates=[],
            )

        if hotel["id"] == "H-DEL-1":
            hotel.update(
                price_per_night=2400,
                rating=4.0,
                full_dates=[],
            )

        if hotel["id"] == "H-DEL-2":
            hotel.update(
                price_per_night=1800,
                rating=3.6,
                full_dates=[],
            )

        if hotel["id"] in (
            "H-GOA-0",
            "H-GOA-1",
            "H-KOC-0",
            "H-KOC-1",
        ):
            hotel["full_dates"] = []

    # ----------------------------------------------
    # 7. VALIDATE DEMO CONDITIONS
    # ----------------------------------------------

    available_demo_flights = [
        flight
        for flight in flights
        if (
            flight["origin"] == "Pune"
            and flight["destination"] == "Goa"
            and flight["date"] == demo_date
            and flight["seats"] > 0
        )
    ]

    assert available_demo_flights, (
        "Expected an available Pune-Goa demo flight."
    )

    assert not any(
        flight["seats"] > 0
        for flight in flights
        if (
            flight["origin"] == "Bengaluru"
            and flight["destination"] == "Kochi"
            and flight["date"] == sold_out_date
        )
    ), "Expected Bengaluru-Kochi flights to be sold out."

    return db


# --------------------------------------------------
# 8. SAVE GENERATED DATA
# --------------------------------------------------

if __name__ == "__main__":

    db = build()

    OUT.parent.mkdir(parents=True, exist_ok=True)

    OUT.write_text(
        json.dumps(db),
        encoding="utf-8",
    )

    total_sold_out = sum(
        flight["seats"] == 0
        for flight in db["flights"]
    )

    print("=== Synthetic YatraMitra market written ===")
    print(f"Cities: {len(db['cities'])}")
    print(f"Travel dates: {len(db['dates'])}")
    print(f"First date: {db['dates'][0]}")
    print(f"Last date: {db['dates'][-1]}")
    print(f"Flights: {len(db['flights'])}")
    print(f"Trains: {len(db['trains'])}")
    print(f"Hotels: {len(db['hotels'])}")
    print(f"Weather rows: {len(db['weather'])}")

    print(
        f"Flights sold out: {total_sold_out} "
        f"of {len(db['flights'])} "
        f"({100 * total_sold_out / len(db['flights']):.1f}%)"
    )
