# Multi-Channel Chatbot in Python



Dieses Teilprüfungsprojekt erweitert den bestehenden Chatbot\_Starter um einen Multi-Channel Chatbot, der über Telegram und eine Flask-Webanwendung erreichbar ist, um Wetterabfragen zu beantworten. Die Kernlogik ist plattformunabhängig in core.py gekapselt, während telegram\_bot.py und app.py als kanalspezifische Adapter dienen, was der im Skript empfohlenen Trennung von Geschäftslogik und Plattform-Schicht entspricht und dabei auch skalierbar und modular bleibt.





## Projektstruktur



* chatbot.py – einfacher lokaler Konsolen-Chatbot aus der Teilprüfung 1
* core.py – gemeinsame Chatbot-Logik für Wetter und Terminbuchung
* telegram\_bot.py – Telegram-Bot mit Telegram Bot API und Polling für Entwicklung
* app.py – Flask-Webanwendung
* templates/index.html – Weboberfläche mit Formularen (von KI geschrieben - ich kenne mich mit Frontend nicht aus)
* static/app.js – AJAX-Logik für asynchrone Anfragen
* requirements.txt – benötigte Pakete



## Architektur

Die Anwendung verwendet eine plattformübergreifende Logik, die eingehende Nachrichten in ein internes Format übersetzt und dann über dieselben Funktionen verarbeitet. Genau dieses Muster wird im Skript für Multi-Channel-Chatbots beschrieben: gemeinsame Core-Logik plus plattformspezifische Adapter.

* Geschäftslogik - 'ChatbotCore' in core.py verarbeitet Wetter- und Terminanfragen
* Übersetzungsschicht - 'InternalMessage' standardisiert eingehende Nachrichten für alle Kanäle
* Plattformschicht - telegram\\\_bot.py' nutzt die Telegram Bot API, app.py stellt die Flask-Webschnittstelle bereit



## Telegram-Bot



Der Telegram-Bot reagiert auf:

* '/wetter \[Stadt]' – ruft aktuelle Wetterdaten über die OpenWeatherMap API ab
* '/termin \[Datum] \[Zeit]' – sendet eine fiktive Buchungsbestätigung
* '/start' oder '/help' – zeigt die Hilfe an



Für Entwicklung wird Polling verwendet, was laut Skript einfacher für Tests ist als Webhooks. Für produktive Einsätze wäre ein Webhook sinnvoller, da er effizienter arbeitet.



## Webanwendung mit Flask



Die Webanwendung stellt zwei Formulare bereit:

* Wetteranfrage nach Stadt
* Terminbuchung mit Datum und Uhrzeit



Zusätzlich gibt es ein kleines Chatfeld, das dieselben Kommandos wie Telegram akzeptiert. Die Verarbeitung erfolgt asynchron mit 'fetch()' in 'static/app.js', sodass Antworten ohne Neuladen der Seite angezeigt werden, wie in der Aufgabenstellung gefordert.



## Setup



1. venv aktivieren (venv liegt eine Ebene höcher als der Chatbot, damit Batch Dateien funktionieren)
2. cd zu project folder und Pakete installieren:

```bash
   pip install -r requirements.txt
   ```

3. OpenWeatherMap API-Key setzen:

```bash
   set OPENWEATHER\_API\_KEY= <dein\_api\_key>
   ```

Um API Key zu holen, bei 'https://openweathermap.org/appid' kostenlosen Account erstellen und bei 'Account' ->'my API Keys' einen Key ziehen.



4. Optional Telegram-Token setzen:

```bash
   set TELEGRAM\_BOT\_TOKEN= <dein\_token>
   ```

Um API Key zu holen, bei Telegram nach @BotFather suchen, im chat \\newbot eingeben, und dem Bot einen Namen geben (muss in 'Bot' enden). 



## Starten



Für automatisches starten können die Batch Files verwendet werden (für Web und für TG). Die venv muss eine Folder Ebene höher als die Batch datei liegen, damit die funktioniert.



### Flask-Webanwendung



```bash
python app.py
```

Dann im Browser 'http://127.0.0.1:5000' öffnen.



### Telegram-Bot



Benötigt ein separates cmd Fenster. (Token wieder eingragen nicht vergessen)



```bash
python telegram\_bot.py
```



## Beispiele



* Telegram: '/wetter Berlin'
* Telegram: '/termin 20.07.2026 10:00'
* Web: Formular ausfüllen oder im Chat '/wetter Kassel' eingeben.











