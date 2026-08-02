
"""
Weather CLI App
----------------
Fetches current weather and a short forecast for any city, using the
free Open-Meteo API (no API key required).

Usage:
    python weather.py                # interactive prompt
    python weather.py "Delhi"        # pass a city name directly
    python weather.py "New York" --units imperial
"""

import argparse
import sys
from datetime import datetime

import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# WMO weather interpretation codes -> human readable description + emoji
WEATHER_CODES = {
    0: ("Clear sky", "☀️"),
    1: ("Mainly clear", "🌤️"),
    2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"),
    48: ("Depositing rime fog", "🌫️"),
    51: ("Light drizzle", "🌦️"),
    53: ("Moderate drizzle", "🌦️"),
    55: ("Dense drizzle", "🌧️"),
    56: ("Light freezing drizzle", "🌧️"),
    57: ("Dense freezing drizzle", "🌧️"),
    61: ("Slight rain", "🌧️"),
    63: ("Moderate rain", "🌧️"),
    65: ("Heavy rain", "🌧️"),
    66: ("Light freezing rain", "🌧️"),
    67: ("Heavy freezing rain", "🌧️"),
    71: ("Slight snow fall", "🌨️"),
    73: ("Moderate snow fall", "🌨️"),
    75: ("Heavy snow fall", "❄️"),
    77: ("Snow grains", "❄️"),
    80: ("Slight rain showers", "🌦️"),
    81: ("Moderate rain showers", "🌧️"),
    82: ("Violent rain showers", "⛈️"),
    85: ("Slight snow showers", "🌨️"),
    86: ("Heavy snow showers", "❄️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with slight hail", "⛈️"),
    99: ("Thunderstorm with heavy hail", "⛈️"),
}


def geocode_city(city_name):
    """Look up latitude/longitude/timezone info for a city name."""
    params = {"name": city_name, "count": 1, "language": "en", "format": "json"}
    resp = requests.get(GEOCODE_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    results = data.get("results")
    if not results:
        return None

    place = results[0]
    return {
        "name": place.get("name"),
        "country": place.get("country"),
        "admin1": place.get("admin1"),
        "latitude": place.get("latitude"),
        "longitude": place.get("longitude"),
        "timezone": place.get("timezone"),
    }


def fetch_weather(lat, lon, timezone="auto", units="metric"):
    """Fetch current weather + 5-day daily forecast for given coordinates."""
    temp_unit = "fahrenheit" if units == "imperial" else "celsius"
    wind_unit = "mph" if units == "imperial" else "kmh"

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,"
        "weather_code,wind_speed_10m,wind_direction_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
        "precipitation_probability_max",
        "temperature_unit": temp_unit,
        "wind_speed_unit": wind_unit,
        "timezone": timezone,
        "forecast_days": 5,
    }
    resp = requests.get(FORECAST_URL, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


def describe_code(code):
    return WEATHER_CODES.get(code, ("Unknown", "❓"))


def print_report(place, weather, units):
    temp_symbol = "°F" if units == "imperial" else "°C"
    speed_symbol = "mph" if units == "imperial" else "km/h"

    current = weather["current"]
    daily = weather["daily"]

    desc, emoji = describe_code(current["weather_code"])

    location_label = place["name"]
    if place.get("admin1"):
        location_label += f", {place['admin1']}"
    if place.get("country"):
        location_label += f", {place['country']}"

    print("=" * 50)
    print(f"  Weather for {location_label}")
    print("=" * 50)
    print(f"{emoji}  {desc}")
    print(f"Temperature:      {current['temperature_2m']}{temp_symbol}")
    print(f"Feels like:       {current['apparent_temperature']}{temp_symbol}")
    print(f"Humidity:         {current['relative_humidity_2m']}%")
    print(f"Wind:             {current['wind_speed_10m']} {speed_symbol}")
    print(f"As of:            {current['time']}")

    print("\n5-Day Forecast")
    print("-" * 50)
    for i, date_str in enumerate(daily["time"]):
        d = datetime.fromisoformat(date_str)
        day_name = d.strftime("%a %d %b")
        code = daily["weather_code"][i]
        desc, emoji = describe_code(code)
        tmax = daily["temperature_2m_max"][i]
        tmin = daily["temperature_2m_min"][i]
        rain_chance = daily["precipitation_probability_max"][i]
        print(
            f"{day_name:<12} {emoji}  {desc:<22} "
            f"{tmin:>5}{temp_symbol} - {tmax:>5}{temp_symbol}   "
            f"Rain: {rain_chance}%"
        )
    print("=" * 50)


def run(city_name, units):
    try:
        place = geocode_city(city_name)
    except requests.exceptions.RequestException as e:
        print(f"Error: could not reach the geocoding service ({e})", file=sys.stderr)
        return 1

    if place is None:
        print(f"Sorry, no location found for '{city_name}'.", file=sys.stderr)
        return 1

    try:
        weather = fetch_weather(
            place["latitude"], place["longitude"], place["timezone"], units
        )
    except requests.exceptions.RequestException as e:
        print(f"Error: could not reach the weather service ({e})", file=sys.stderr)
        return 1

    print_report(place, weather, units)
    return 0


def main():
    parser = argparse.ArgumentParser(description="Get the weather for any city.")
    parser.add_argument("city", nargs="?", help="City name, e.g. 'Delhi'")
    parser.add_argument(
        "--units",
        choices=["metric", "imperial"],
        default="metric",
        help="Units for temperature/wind (default: metric)",
    )
    args = parser.parse_args()

    city = args.city
    if not city:
        try:
            city = input("Enter a city name: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 1

    if not city:
        print("No city entered.", file=sys.stderr)
        return 1

    return run(city, args.units)


if __name__ == "__main__":
    sys.exit(main())
