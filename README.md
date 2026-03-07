<<<<<<< HEAD
# CeliMap

CeliMap ist eine webbasierte Python-Anwendung zur Suche nach glutenfreien Restaurants, Cafés und Bäckereien in der näheren Umgebung.  
Die Anwendung richtet sich an Menschen mit Zöliakie oder Glutenunverträglichkeit und bietet eine übersichtliche, kartenbasierte Darstellung geeigneter Lokale.

---

## Projektbeschreibung

Die Anwendung zeigt Lokale aus einer SQLite-Datenbank auf einer interaktiven Karte an.  
Der aktuelle Standort der Nutzerin bzw. des Nutzers kann über die Browser-Geolocation ermittelt werden.  
Zusätzlich können neue Lokale über ein Formular zur Datenbank hinzugefügt werden.

Eine optionale Routenfunktion ermöglicht die Anzeige des Weges vom aktuellen Standort zum ausgewählten Ziel.

---

## Funktionen

- Anzeige des eigenen Standorts über Browser-Geolocation
- Interaktive Kartenansicht auf Basis von OpenStreetMap (Folium)
- Anzeige von Restaurants, Cafés und Bäckereien aus einer SQLite-Datenbank
- Filterung nach Radius und Kategorie
- Hinzufügen neuer Einträge über ein Webformular
- Routenberechnung zu einem ausgewählten Lokal
- Automatisierte Unit-Tests zur Qualitätssicherung

---

## Verwendete Technologien

- Python 3
- Flask (Webframework)
- Folium / Leaflet (Kartenvisualisierung)
- SQLite (Datenbank)
- JavaScript (Frontend-Interaktionen)
- pytest (Unit-Tests)

---

## Installation und Start

### Virtuelle Umgebung erstellen
```bash
python -m venv venv
source venv/bin/activate

#Abhängigkeiten installieren 
pip install -r requirements.txt

#Anwendung starten 
python app.py
=======
# celimap
>>>>>>> 95d2277bca02b9c6e85d81726671a38dd811a3ab
