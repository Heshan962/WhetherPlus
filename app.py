
from flask import Flask, render_template, request
import requests

app = Flask(__name__)

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def get_weather(city):
    # Step 1: Find city coordinates
    geo_response = requests.get(
        GEO_URL,
        params={
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json"
        },
        timeout=10
    )
    geo_response.raise_for_status()

    locations = geo_response.json().get("results", [])

    if not locations:
        raise ValueError("City not found.")

    location = locations[0]

    latitude = location["latitude"]
    longitude = location["longitude"]

    # Step 2: Get current weather
    weather_response = requests.get(
        WEATHER_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": (
                "temperature_2m,"
                "relative_humidity_2m,"
                "apparent_temperature,"
                "weather_code,"
                "wind_speed_10m,"
                "surface_pressure"
            ),
            "timezone": "auto"
        },
        timeout=10
    )
    weather_response.raise_for_status()

    current = weather_response.json()["current"]

    weather_codes = {
        0: "Clear Sky",
        1: "Mainly Clear",
        2: "Partly Cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing Rime Fog",
        51: "Light Drizzle",
        53: "Moderate Drizzle",
        55: "Dense Drizzle",
        61: "Slight Rain",
        63: "Moderate Rain",
        65: "Heavy Rain",
        71: "Slight Snow",
        73: "Moderate Snow",
        75: "Heavy Snow",
        80: "Rain Showers",
        81: "Moderate Rain Showers",
        82: "Heavy Rain Showers",
        95: "Thunderstorm"
    }

    return {
        "city": location["name"],
        "country": location.get("country", ""),
        "temperature": current["temperature_2m"],
        "feels_like": current["apparent_temperature"],
        "humidity": current["relative_humidity_2m"],
        "wind": current["wind_speed_10m"],
        "pressure": current["surface_pressure"],
        "condition": weather_codes.get(
            current["weather_code"], "Other Conditions"
        ),
        "time": current["time"]
    }


@app.route("/", methods=["GET", "POST"])
def home():
    weather = None
    error = None

    if request.method == "POST":
        city = request.form.get("city", "").strip()

        if not city:
            error = "Please enter a city name."
        else:
            try:
                weather = get_weather(city)
            except ValueError as e:
                error = str(e)
            except requests.RequestException:
                error = "Weather service is temporarily unavailable."
            except (KeyError, TypeError, IndexError):
                error = "Unexpected response from weather service."

    return render_template(
        "index.html",
        weather=weather,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)
