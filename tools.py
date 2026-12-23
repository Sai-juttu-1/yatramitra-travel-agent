
"""YatraMitra tool layer.

World provides access to lightweight travel data.
Registry validates and executes the five agent tools.
"""

import threading

import travel_data


# --------------------------------------------------
# 1. TOOL DEFINITIONS
# --------------------------------------------------

SPECS = {
    "search_flights": {
        "doc": "Search available flights for a route and date.",
        "params": {
            "origin": "str",
            "destination": "str",
            "date": "str",
        },
    },
    "search_trains": {
        "doc": "Search available trains for a route and date.",
        "params": {
            "origin": "str",
            "destination": "str",
            "date": "str",
        },
    },
    "search_hotels": {
        "doc": "Search hotels in a city within a nightly price limit.",
        "params": {
            "city": "str",
            "max_price_per_night": "int",
            "check_in": "str",
        },
    },
    "get_weather": {
        "doc": "Get weather information for a city and date.",
        "params": {
            "city": "str",
            "date": "str",
        },
    },
    "book_hotel": {
        "doc": "Book a hotel after human confirmation.",
        "params": {
            "hotel_id": "str",
            "check_in": "str",
            "nights": "int",
            "idempotency_key": "str?",
        },
    },
}


# --------------------------------------------------
# 2. WORLD
# --------------------------------------------------

class World:

    def __init__(self, db=None):
        # db is retained for compatibility with older exercises.
        self.db = db
        self.bookings = []
        self.fail_next = {}
        self.log = []
        self.lock = threading.Lock()

    @property
    def _cities(self):
        return travel_data.CITIES

    @property
    def _dates(self):
        return travel_data.DATES

    def _city(self, city):
        if not isinstance(city, str):
            raise ValueError("City must be a string.")

        city = city.strip()

        if city in self._cities:
            return city

        aliases = {
            "Bangalore": "Bengaluru",
            "Bombay": "Mumbai",
            "Cochin": "Kochi",
            "Vizag": "Visakhapatnam",
        }

        fixed = aliases.get(city)

        if fixed and fixed in self._cities:
            return fixed

        raise ValueError(
            f"unknown city '{city}'. "
            "Please use a supported city name."
        )

    def _date(self, date):
        if not isinstance(date, str):
            raise ValueError("Date must be YYYY-MM-DD.")

        if date not in self._dates:
            raise ValueError(
                f"Date '{date}' is outside the supported travel dates."
            )

        return date

    # --------------------------------------------------
    # FLIGHTS
    # --------------------------------------------------

    def search_flights(self, origin, destination, date):

        origin = self._city(origin)
        destination = self._city(destination)
        date = self._date(date)

        if origin == destination:
            raise ValueError("Origin and destination must be different.")

        rows = travel_data.flights_for_route(
            origin, destination, date
        )

        return [
            row for row in rows
            if row.get("seats", 0) > 0
        ]

    # --------------------------------------------------
    # TRAINS
    # --------------------------------------------------

    def search_trains(self, origin, destination, date):

        origin = self._city(origin)
        destination = self._city(destination)
        date = self._date(date)

        if origin == destination:
            raise ValueError("Origin and destination must be different.")

        rows = travel_data.trains_for_route(
            origin, destination, date
        )

        return [
            row for row in rows
            if row.get("seats", 0) > 0
        ]

    # --------------------------------------------------
    # HOTELS
    # --------------------------------------------------

    def search_hotels(
        self,
        city,
        max_price_per_night,
        check_in
    ):

        city = self._city(city)
        check_in = self._date(check_in)

        if (
            isinstance(max_price_per_night, bool)
            or not isinstance(max_price_per_night, int)
            or max_price_per_night < 0
        ):
            raise ValueError("Hotel price limit must be a non-negative integer.")

        return travel_data.hotels_for_city(
            city,
            max_price_per_night,
            check_in
        )

    # --------------------------------------------------
    # WEATHER
    # --------------------------------------------------

    def get_weather(self, city, date):

        city = self._city(city)
        date = self._date(date)

        return travel_data.weather_for_city(city, date)

    # --------------------------------------------------
    # HOTEL BOOKING
    # --------------------------------------------------

    
    def book_hotel(
        self,
        hotel_id,
        check_in,
        nights,
        idempotency_key=None
    ):
        check_in = self._date(check_in)

        if not isinstance(hotel_id, str) or not hotel_id.strip():
            raise ValueError("A valid hotel ID is required.")

        if (
            isinstance(nights, bool)
            or not isinstance(nights, int)
            or nights < 1
        ):
            raise ValueError("Nights must be a positive integer.")

        hotel_rows = travel_data.hotels_for_city_by_id(hotel_id)

        if not hotel_rows:
            raise ValueError(f"Hotel '{hotel_id}' was not found.")

        hotel = hotel_rows[0]

        available = travel_data.hotels_for_city(
            hotel["city"], 100000, check_in
        )

        if not any(row["id"] == hotel_id for row in available):
            raise ValueError("This hotel is not available on that date.")

        with self.lock:
            if idempotency_key:
                for existing in self.bookings:
                    if existing["idempotency_key"] == idempotency_key:
                        duplicate = existing.copy()
                        duplicate["duplicate_request"] = True
                        return duplicate

            total = hotel["price_per_night"] * nights

            booking = {
                "booking_id": f"BK-{len(self.bookings) + 1:05d}",
                "hotel_id": hotel_id,
                "hotel": hotel["name"],
                "hotel_name": hotel["name"],
                "city": hotel["city"],
                "check_in": check_in,
                "nights": nights,
                "price_per_night": hotel["price_per_night"],
                "total_rs": total,
                "total": total,
                "status": "confirmed",
                "idempotency_key": idempotency_key,
                "duplicate_request": False,
            }

            self.bookings.append(booking)
            return booking



# --------------------------------------------------
# 3. REGISTRY
# --------------------------------------------------

class Registry:

    def __init__(self, world):

        self.world = world

        self.methods = {
            "search_flights": world.search_flights,
            "search_trains": world.search_trains,
            "search_hotels": world.search_hotels,
            "get_weather": world.get_weather,
            "book_hotel": world.book_hotel,
        }

    def call(self, name, args, confirm=None):

        if name not in SPECS:
            return {
                "ok": False,
                "error": f"Unknown tool: {name}",
            }

        if not isinstance(args, dict):
            return {
                "ok": False,
                "error": "Tool arguments must be a dictionary.",
            }

        spec = SPECS[name]
        params = spec["params"]

        required = [
            key for key, value in params.items()
            if not value.endswith("?")
        ]

        missing = [key for key in required if key not in args]

        if missing:
            return {
                "ok": False,
                "error": f"Missing arguments: {', '.join(missing)}",
            }

        unknown = [key for key in args if key not in params]

        if unknown:
            return {
                "ok": False,
                "error": f"Unknown arguments: {', '.join(unknown)}",
            }

        # Validate basic argument types.
        for key, kind in params.items():

            if key not in args:
                continue

            value = args[key]

            if kind.startswith("str") and not isinstance(value, str):
                return {
                    "ok": False,
                    "error": f"{key} must be a string.",
                }

            if kind == "int" and (
                isinstance(value, bool)
                or not isinstance(value, int)
            ):
                return {
                    "ok": False,
                    "error": f"{key} must be an integer.",
                }

        # Booking requires human confirmation.
        if name == "book_hotel":

            if confirm is None:
                return {
                    "ok": False,
                    "error": "Human confirmation is required before booking.",
                }

            try:
                approved = confirm(name, args)
            except Exception as exc:
                return {
                    "ok": False,
                    "error": f"Confirmation failed: {exc}",
                }

            if not approved:
                return {
                    "ok": False,
                    "error": "Booking was not approved by the user.",
                }

        try:

            if self.world.fail_next.get(name):
                self.world.fail_next[name] = False
                raise RuntimeError("Injected tool failure.")

            method = self.methods[name]
            result = method(**args)

            self.world.log.append({
                "tool": name,
                "args": args.copy(),
                "ok": True,
            })

            return {
                "ok": True,
                "result": result,
            }

        except Exception as exc:

            self.world.log.append({
                "tool": name,
                "args": args.copy(),
                "ok": False,
                "error": str(exc),
            })

            return {
                "ok": False,
                "error": str(exc),
            }
