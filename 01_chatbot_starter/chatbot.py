import re
import unicodedata
from collections import deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class ConversationContext:
    history: deque[Dict[str, str]] = field(default_factory=lambda: deque(maxlen=12))
    current_intent: Optional[str] = None
    last_completed_intent: Optional[str] = None
    entities: Dict[str, str] = field(default_factory=dict)
    slots: Dict[str, str] = field(default_factory=dict)
    dialog_state: str = "idle"


### Allows the chatbot to normalize text input, handling case and special characters
class TextNormalizer:
    @staticmethod
    def normalize(text: str) -> str:
        text = text.strip().lower()
        return unicodedata.normalize("NFC", text)

    @staticmethod
    def ascii_fallback(text: str) -> str:
        replacements = {
            "ä": "ae",
            "ö": "oe",
            "ü": "ue",
            "ß": "ss",
        }
        normalized = TextNormalizer.normalize(text)
        for old, new in replacements.items():
            normalized = normalized.replace(old, new)
        return normalized


### Basic context recognition and intent recognition
class IntentRecognizer:
    def __init__(self):
        self.intent_keywords = {
            "greeting": ["hallo", "hi", "hey", "guten tag", "servus"],
            "get_hours": ["öffnungszeit", "geöffnet", "offen", "wann habt ihr auf", "wann macht ihr auf", "wann öffnet ihr"],
            "make_reservation": ["reservieren", "reservierung", "buchen", "buchung", "tisch"],
            "get_menu": ["speisekarte", "menü", "essen", "gerichte"],
            "goodbye": ["tschüss", "auf wiedersehen", "bye"],
            "thanks": ["danke", "vielen dank", "thanks", "thank you"],
        }

    def recognize(self, text: str, current_state: str = "idle") -> str:
        normalized = TextNormalizer.ascii_fallback(text)

        if current_state == "awaiting_slot" and self._looks_like_slot_answer(normalized):
            return "provide_slot"

        for intent, keywords in self.intent_keywords.items():
            if any(keyword in normalized for keyword in keywords):
                return intent

        if self._looks_like_slot_answer(normalized):
            return "provide_slot"

        return "unknown"

    @staticmethod
    def _looks_like_slot_answer(text: str) -> bool:
        patterns = [
            r"\b(heute|morgen|uebermorgen|übermorgen|montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag)\b",
            r"\b\d{1,2}[:.]\d{2}\b",
            r"\bum\s*\d{1,2}\b",
            r"\b\d{1,2}\s*uhr\b",
            r"\b\d+\s*(personen|person|gaeste|gäste|gast)\b",
            r"\b\d{1,2}\.\d{1,2}\.?\b",
        ]
        return any(re.search(pattern, text) for pattern in patterns)


### Date and Time definitions for entity extraction
class EntityExtractor:
    DATE_PATTERN = re.compile(
        r"\b(heute|morgen|übermorgen|uebermorgen|montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag|\d{1,2}\.\d{1,2}\.?)(?!\d)\b",
        re.IGNORECASE,
    )
    PERSON_PATTERN = re.compile(r"\b(\d+)\s*(personen|person|gäste|gaeste|gast)\b", re.IGNORECASE)

    def extract(self, text: str) -> Dict[str, str]:
        entities: Dict[str, str] = {}
        normalized = TextNormalizer.normalize(text)
        ascii_text = TextNormalizer.ascii_fallback(text)

        date_match = self.DATE_PATTERN.search(normalized)
        if date_match:
            entities["date"] = date_match.group(1)

        person_match = self.PERSON_PATTERN.search(normalized)
        if person_match:
            entities["person_count"] = person_match.group(1)

        time_value = self._extract_time(normalized, ascii_text)
        if time_value:
            entities["time"] = time_value

        return entities

    def _extract_time(self, text: str, ascii_text: str) -> Optional[str]:
        patterns = [
            r"\b(?:um\s*)?(\d{1,2})[:.](\d{2})(?:\s*uhr)?(?:\s*(morgens|vormittags|nachmittags|abends))?\b",
            r"\b(?:um\s*)?(\d{1,2})\s*uhr(?:\s*(morgens|vormittags|nachmittags|abends))?\b",
            r"\b(?:um\s*)(\d{1,2})(?:\s*(morgens|vormittags|nachmittags|abends))?\b",
        ]
### Regex to extract time, date, and person count from user input
        for pattern in patterns:
            match = re.search(pattern, ascii_text, re.IGNORECASE)
            if not match:
                continue

            hour = int(match.group(1))
            minute = 0
            qualifier = None

            if len(match.groups()) >= 2 and match.group(2) and match.group(2).isdigit():
                minute = int(match.group(2))
                qualifier = match.group(3) if len(match.groups()) >= 3 else None
            else:
                qualifier = match.group(2) if len(match.groups()) >= 2 else None

            if qualifier in {"nachmittags", "abends"} and 1 <= hour <= 11:
                hour += 12
            if qualifier in {"morgens", "vormittags"} and hour == 12:
                hour = 0

            if 0 <= hour <= 23 and 0 <= minute <= 59:
                return f"{hour:02d}:{minute:02d}"

        return None


class ContextManager:
    def __init__(self):
        self.context = ConversationContext()

    def update(self, user_message: str, intent: str, entities: Dict[str, str]):
        self.context.history.append({"role": "user", "text": user_message})
        self.context.current_intent = intent
        self.context.entities.update(entities)

        if intent in {"make_reservation", "provide_slot"}:
            self.context.slots.update(entities)
            missing = self.get_missing_slots()
            self.context.dialog_state = "awaiting_slot" if missing else "ready_to_confirm"
        elif intent == "cancel_reservation":
            self.context.slots.clear()
            self.context.dialog_state = "idle"
        elif intent not in {"thanks", "goodbye", "greeting"}:
            self.context.dialog_state = "idle"

    def add_bot_message(self, response: str):
        self.context.history.append({"role": "bot", "text": response})

    def get_missing_slots(self) -> List[str]:
        required_slots = ["date", "time", "person_count"]
        return [slot for slot in required_slots if slot not in self.context.slots]

    def clear_reservation_flow(self):
        self.context.last_completed_intent = "make_reservation"
        self.context.slots.clear()
        self.context.dialog_state = "idle"


class SimpleChatbot:
    def __init__(self):
        self.intent_recognizer = IntentRecognizer()
        self.entity_extractor = EntityExtractor()
        self.context_manager = ContextManager()

    def opening_message(self) -> str:
        return "Hallo! Wie kann ich Ihnen helfen?"

    def generate_response(self, text: str) -> str:
        ctx = self.context_manager.context
        intent = self.intent_recognizer.recognize(text, ctx.dialog_state)
        entities = self.entity_extractor.extract(text)
        self.context_manager.update(text, intent, entities)
        ctx = self.context_manager.context

        if intent == "greeting":
            response = "Hallo! Wie kann ich Ihnen helfen?"
        elif intent == "get_hours":
            response = "Wir sind täglich von 11:00 bis 22:00 Uhr geöffnet."
        elif intent == "get_menu":
            response = "Unsere Speisekarte enthält Pizza, Pasta, Salate und Desserts."
        elif intent == "cancel_reservation":
            response = "Ihre aktuelle Reservierungsanfrage wurde zurückgesetzt."
        elif intent == "thanks":
            response = "Gern geschehen!"
        elif intent == "goodbye":
            response = "Auf Wiedersehen!"
        elif ctx.dialog_state == "awaiting_slot":
            missing = self.context_manager.get_missing_slots()
            slot_questions = {
                "date": "Für welches Datum möchten Sie reservieren?",
                "time": "Um wie viel Uhr möchten Sie reservieren?",
                "person_count": "Für wie viele Personen ist die Reservierung?",
            }
            response = slot_questions[missing[0]]
        elif ctx.dialog_state == "ready_to_confirm":
            response = (
                f"Ich habe eine Reservierung für {ctx.slots['person_count']} Personen am "
                f"{ctx.slots['date']} um {ctx.slots['time']} notiert."
            )
            self.context_manager.clear_reservation_flow()
        elif intent == "make_reservation":
            response = "Gerne. Für welches Datum möchten Sie reservieren?"
        else:
            response = "Das habe ich leider nicht verstanden. Können Sie es anders formulieren?"

        self.context_manager.add_bot_message(response)
        return response


if __name__ == "__main__":
    bot = SimpleChatbot()
    print(f"Bot: {bot.opening_message()}")
    while True:
        user_input = input("Sie: ")
        if user_input.lower() in {"exit", "quit"}:
            print("Bot: Auf Wiedersehen!")
            break
        print("Bot:", bot.generate_response(user_input))
