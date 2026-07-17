from flask import Flask, jsonify, render_template, request
from core import ChatbotCore, InternalMessage

app = Flask(__name__)
core = ChatbotCore()

### Gets the template for the front end of the chatbot application
@app.route("/")
def index():
    return render_template("index.html")

### Receives general chat messages from the web frontend and then forwards them to the chatbot core, and returns the bot reply as JSON
@app.route("/api/chat", methods=["POST"])
def api_chat():
    payload = request.get_json() or {}
    text = payload.get("text", "")
    response = core.process_message(InternalMessage(user_id="web-user", text=text, channel="web"))
    return jsonify({"response": response})

### Receives a weather request from the frontend, extracts the city name, and returns the weather result as JSON
@app.route("/api/weather", methods=["POST"])
def api_weather():
    payload = request.get_json() or {}
    city = payload.get("city", "").strip()
    response = core.handle_weather_form(city)
    return jsonify({"response": response})


### Receives a booking request from the frontend, extracts the date and time, and returns the booking confirmation as JSON
@app.route("/api/booking", methods=["POST"])
def api_booking():
    payload = request.get_json() or {}
    date = payload.get("date", "").strip()
    time = payload.get("time", "").strip()
    if not date or not time:
        return jsonify({"response": "Bitte Datum und Uhrzeit eingeben."}), 400
    response = core.confirm_booking(date, time)
    return jsonify({"response": response})


if __name__ == "__main__":
    app.run(debug=True)
