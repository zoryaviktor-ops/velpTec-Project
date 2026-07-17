import os
import re
import requests
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Optional


@dataclass
class InternalMessage:
    user_id: str
    text: str
    channel: str

### Weather Service portion is self explanatory, it fetches weather data from OpenWeatherMap API and returns a structured response
class WeatherService:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENWEATHER_API_KEY")
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"

    def get_weather(self, city: str) -> Dict[str, str]:
        if not self.api_key:
            return {
                "ok": False,
                "message": "Kein OpenWeatherMap API-Key gefunden. Bitte OPENWEATHER_API_KEY setzen.",
            }

        try:
            response = requests.get(
                self.base_url,
                params={"q": city, "appid": self.api_key, "units": "metric", "lang": "de"},
                timeout=10,
            )
            data = response.json()
        except requests.RequestException:
            return {"ok": False, "message": "Wetterdienst momentan nicht erreichbar."}

        if response.status_code != 200:
            return {"ok": False, "message": data.get("message", "Stadt nicht gefunden.")}

        description = data["weather"][0]["description"]
        temperature = round(data["main"]["temp"])
        feels_like = round(data["main"]["feels_like"])
        return {
            "ok": True,
            "city": data["name"],
            "description": description,
            "temperature": str(temperature),
            "feels_like": str(feels_like),
        }

### Creates basic Metadata for a booking, including a unique booking ID based on the current timestamp
class BookingService:
    @staticmethod
    def create_booking(date: str, time: str) -> Dict[str, str]:
        booking_id = f"TERM-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        return {
            "ok": True,
            "booking_id": booking_id,
            "date": date,
            "time": time,
        }

### The ChatbotCore class is the main logic handler for the chatbot, processing messages and delegating to the appropriate services
class ChatbotCore:
    def __init__(self):
        self.weather_service = WeatherService()
        self.booking_service = BookingService()

    def process_message(self, message: InternalMessage) -> str:
        text = message.text.strip()
        if not text:
            return self.help_text(message.channel)

        if text.startswith("/wetter"):
            return self.handle_weather_command(text)
        if text.startswith("/termin"):
            return self.handle_booking_command(text)

        lowered = text.lower()
        if any(word in lowered for word in ["hilfe", "help", "start"]):
            return self.help_text(message.channel)
        if lowered.startswith("wetter "):
            return self.handle_weather_form(text[7:].strip())
        if lowered.startswith("termin "):
            return self.handle_booking_free_text(text[7:].strip())

        return (
            "Ich kann Ihnen mit Wetterinfos und Terminbuchungen helfen. "
            "Nutzen Sie /wetter [Stadt] oder /termin [Datum] [Zeit]."
        )

    def handle_weather_command(self, text: str) -> str:
        parts = text.split(maxsplit=1)
        if len(parts) < 2:
            return "Bitte verwenden Sie: /wetter [Stadt]"
        return self.handle_weather_form(parts[1].strip())

    def handle_weather_form(self, city: str) -> str:
        result = self.weather_service.get_weather(city)
        if not result["ok"]:
            return f"Wetterabfrage fehlgeschlagen: {result['message']}"
        return (
            f"Aktuelles Wetter in {result['city']}: {result['description']}, "
            f"{result['temperature']}°C, gefühlt wie {result['feels_like']}°C."
        )

    def handle_booking_command(self, text: str) -> str:
        parts = text.split(maxsplit=2)
        if len(parts) < 3:
            return "Bitte verwenden Sie: /termin [Datum] [Zeit]"
        date = parts[1].strip()
        time = parts[2].strip()
        return self.confirm_booking(date, time)

    def handle_booking_free_text(self, text: str) -> str:
        match = re.match(r"(.+)\s+(\d{1,2}:\d{2}|\d{1,2}\.\d{2}|\d{1,2}\s*uhr.*)$", text, re.IGNORECASE)
        if not match:
            return "Bitte geben Sie Terminanfragen im Format Datum + Uhrzeit an, z. B. 20.07.2026 10:00."
        date = match.group(1).strip()
        time = self.normalize_time(match.group(2).strip())
        return self.confirm_booking(date, time)

    def confirm_booking(self, date: str, time: str) -> str:
        booking = self.booking_service.create_booking(date, self.normalize_time(time))
        return (
            f"Terminbuchung bestätigt. Datum: {booking['date']}, Uhrzeit: {booking['time']}, "
            f"Buchungsnummer: {booking['booking_id']}."
        )

    @staticmethod
    def normalize_time(value: str) -> str:
        text = value.lower().replace("uhr", "").strip().replace(".", ":")
        if re.fullmatch(r"\d{1,2}", text):
            return f"{int(text):02d}:00"
        if re.fullmatch(r"\d{1,2}:\d{2}", text):
            hour, minute = text.split(":")
            return f"{int(hour):02d}:{int(minute):02d}"
        return value

    @staticmethod
    def help_text(channel: str) -> str:
        if channel == "telegram":
            return (
                "Hallo! Ich bin Ihr Multi-Channel-Chatbot.\n"
                "Befehle:\n"
                "/wetter Berlin\n"
                "/termin 20.07.2026 10:00"
            )
        return "Hallo! Nutzen Sie das Wetter- oder Terminformular oder senden Sie /wetter [Stadt] bzw. /termin [Datum] [Zeit]."
