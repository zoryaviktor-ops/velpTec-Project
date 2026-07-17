import os
import requests
from core import ChatbotCore, InternalMessage

### The Telegram bot implementation that uses long polling to receive messages and respond to them using the ChatbotCore logic
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}" if BOT_TOKEN else None
core = ChatbotCore()

### Sends a message to a specific Telegram chat using the Telegram Bot API
def send_message(chat_id: int, text: str):
    requests.post(f"{BASE_URL}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=10)

### Handles incoming updates from Telegram, processes the message, and sends a response back to the user
def handle_update(update: dict):
    message = update.get("message", {})
    chat = message.get("chat", {})
    text = message.get("text", "")
    chat_id = chat.get("id")
    if not chat_id:
        return

    if text in {"/start", "/help"}:
        send_message(chat_id, core.help_text("telegram"))
        return

    response = core.process_message(InternalMessage(user_id=str(chat_id), text=text, channel="telegram"))
    send_message(chat_id, response)

### Starts the long polling loop to continuously check for new messages from Telegram and handle them
def start_polling():
    if not BOT_TOKEN:
        raise RuntimeError("Bitte TELEGRAM_BOT_TOKEN als Environment Variable setzen.")

    offset = 0
    print("Telegram-Bot läuft. Strg+C zum Stoppen.")
    while True:
        response = requests.get(f"{BASE_URL}/getUpdates", params={"offset": offset, "timeout": 20}, timeout=25)
        data = response.json()
        for update in data.get("result", []):
            handle_update(update)
            offset = update["update_id"] + 1


if __name__ == "__main__":
    start_polling()
