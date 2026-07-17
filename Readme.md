\# Webapp Project Viktor



This Repo contains the initial structure of the project.



a)

Zuerst wurde im Projektordner mit git init ein lokales Git-Repository erstellt. Anschließend wurde eine README.md-Datei angelegt, mit git add README.md zur Staging Area hinzugefügt und mit git commit -m "Initial commit: add README" als erster Commit gespeichert.



b)

Die Datei .gitignore wurde im Hauptverzeichnis des Repositories erstellt. Darin wurden temporäre Dateien, Log-Dateien, Abhängigkeiten aus Paketmanagern sowie von der Entwicklungsumgebung erzeugte Verzeichnisse wie node\_modules/, build/, dist/, .vscode/ und \*.log ausgeschlossen.



c)

Mit git switch -c develop wird ein separater Entwicklungs-Branch erstellt. Anschließend wurde mit git switch -c feature-login noch ein separater Feature-Branch für die Login-Funktion angelegt. Eine (leere) Login Feature Datei wurde angelegt, die im nächsten Schritt gemerged wird.



d)

Nach Abschluss der Entwicklung wurde auf den develop-Branch durch switch -c develop gewechselt und der Feature-Branch mit git merge feature-login zusammengeführt. Aauftretende Konflikte würden manuell in den betroffenen Dateien gelöst warden (im Terminal würde an die betroffenen Dateien gedeutet warden) und danach erneut committet.



e)

Auf GitHub wurde ein neues Remote-Repository erstellt. Danach wurde das lokale Repository mit git remote add origin https://github.com/zoryaviktor-ops/velpTec-Project.git mit dem entfernten Repository verknüpft und der Branch develop mit git push -u origin develop auf GitHub veröffentlicht.



f)

Zur Dokumentation einer neuen Anforderung wurde auf GitHub ein neues Issue mit Titel und Beschreibung erstellt. Anschließend wurde im Repository ein Milestone angelegt und das Issue diesem Meilenstein zugeordnet, um den Fortschritt der Anforderung innerhalb des Projekts nachverfolgen zu können.

