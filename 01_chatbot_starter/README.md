# Einfacher Python-Chatbot

Dieses Starterprojekt setzt die Kernideen für die AI Chatbot Teilprüfungsaufgabe 1 um:
- Intent-Recognition über ein einfaches Keyword-Mapping
- Entity-Extraktion für Datum, Uhrzeit und Personenzahl
- Kontextverwaltung mit Verlauf, Slots und Dialogzustand
- einfache kontextabhängige Antworten

## Teilprüfung 1A
Der Chatbot ist modular aufgebaut und orientiert sich an einer einfachen Chatbot-Pipeline mit klar getrennten Komponenten. Diese Trennung macht das System leichter verständlich, besser wartbar und einfacher erweiterbar, was auch im Skript als Vorteil einer modularen Architektur beschrieben wird:
Input Processing - Die Nutzereingabe wird normalisiert, z. B. durch Kleinschreibung und Unicode-Normalisierung.
Intent Recognition - Die Klasse `IntentRecognizer` erkennt anhand von Schlüsselwörtern die Absicht des Nutzers, z. B. Begrüßung, Reservierung oder Öffnungszeiten.
Entity Extraction - Die Klasse `EntityExtractor` extrahiert konkrete Informationen wie Datum, Uhrzeit und Personenzahl aus dem Text.
Kontextverwaltung - Die Klasse `ContextManager` speichert Verlauf, aktuellen Intent, erkannte Entities, Slots und den Dialogzustand.
Response Generation - Die Klasse `SimpleChatbot` erzeugt auf Basis von Intent, Entities und Kontext eine passende Antwort.
## Teilprüfung 1D
Das Kontextverwaltungssystem speichert den Verlauf der Konversation, den aktuellen Intent, erkannte Entities, bereits gefüllte Slots und einen Dialogzustand wie `idle`, `awaiting_slot` oder `ready_to_confirm`.
Dadurch kann der Bot kontextabhängige Antworten erzeugen. Wenn ein Nutzer zum Beispiel zuerst nur schreibt `Ich möchte reservieren`, fragt der Bot nach fehlenden Informationen. Gibt der Nutzer danach `morgen`, `um 10` oder `4 Personen` ein, erkennt das System diese Angaben als Teil derselben Reservierungsanfrage und speichert sie im Kontext, bis alle benötigten Informationen vollständig sind.


## Projektdateien
- `chatbot.py` – ausführbarer Chatbot
- vscode_settings.json hilft nur die initialisierung aus der venv zu garantieren, ist aber nicht unbedingt nötig

## Start in VS Code
1. Öffne den Ordner `chatbot_starter` in VS Code.
2. Installiere Python von [python.org](https://www.python.org/downloads/) und achte darauf, **Add Python to PATH** zu aktivieren.
3. Installiere in VS Code die Erweiterung **Python** von Microsoft.
4. Öffne die Command Palette mit `Ctrl+Shift+P`.
5. Wähle `Python: Select Interpreter` und nimm den empfohlenen Python-Interpreter.
6. Öffne das integrierte Terminal und starte python chatbot.py

## Beispiel
Möglicher Dialog:
Bot: `Hallo! Wie kann ich Ihnen helfen?`
Nutzer: `Ich möchte reservieren`
Bot: `Für welches Datum möchten Sie reservieren?`
Nutzer: `morgen`
Bot: `Um wie viel Uhr möchten Sie reservieren?`
Nutzer: `um 10`
Bot: `Für wie viele Personen ist die Reservierung?`
Nutzer: `4 Personen`
Bot: `Ich habe eine Reservierung für 4 Personen am morgen um 10:00 notiert.`

## Nächste Ausbaustufen
- spaCy für bessere deutsche Sprachverarbeitung
- mehr Intents und Synonyme
- echte Datumsvalidierung
- Trennung in mehrere Dateien (`intent.py`, `entities.py`, `context.py`)
- einfache GUI
