
from app import app


def test_home_page():
    app.config["TESTING"] = True

    client = app.test_client()
    response = client.get("/")

    assert response.status_code == 200
    assert b"WeatherPulse" in response.data


def test_empty_city():
    app.config["TESTING"] = True

    client = app.test_client()
    response = client.post(
        "/",
        data={"city": ""}
    )

    assert response.status_code == 200
    assert b"Please enter a city name." in response.data


def test_weather_search(monkeypatch):
    app.config["TESTING"] = True

    fake_weather = {
        "city": "Colombo",
        "country": "Sri Lanka",
        "temperature": 29,
        "feels_like": 32,
        "humidity": 75,
        "wind": 12,
        "pressure": 1010,
        "condition": "Partly Cloudy",
        "time": "2026-12-24T12:00"
    }

    monkeypatch.setattr(
        "app.get_weather",
        lambda city: fake_weather
    )

    client = app.test_client()

    response = client.post(
        "/",
        data={"city": "Colombo"}
    )

    assert response.status_code == 200
    assert b"Colombo" in response.data
    assert b"29" in response.data
