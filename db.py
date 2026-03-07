import sqlite3
import os

# ------------------------------
# Datenbankpfad bestimmen
# ------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "restaurants.db")


# ------------------------------
# Verbindung herstellen
# ------------------------------

def get_connection():
    """
    Stellt eine Verbindung zur SQLite Datenbank her.
    Row-Factory sorgt dafür, dass Ergebnisse per Spaltennamen abrufbar sind.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ------------------------------
# Datenbank initialisieren
# ------------------------------

def init_db():
    """
    Erstellt die Tabelle 'restaurants', falls sie noch nicht existiert.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS restaurants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            lat REAL NOT NULL,
            lon REAL NOT NULL,
            address TEXT,
            city TEXT,
            category TEXT,
            is_strict_gluten_free INTEGER,
            source TEXT,
            created_at TEXT,
            updated_at TEXT,
            notes TEXT
        );
        """
    )

    conn.commit()
    conn.close()


# ------------------------------
# Insert-Funktion
# ------------------------------

def insert_restaurant(
    name,
    lat,
    lon,
    address=None,
    city=None,
    category=None,
    is_strict_gluten_free=None,
    source=None,
    created_at=None,
    updated_at=None,
    notes=None,
):
    """
    Fügt einen neuen Restaurant-Datensatz in die Datenbank ein.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO restaurants
        (name, lat, lon, address, city, category,
         is_strict_gluten_free, source, created_at, updated_at, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            name,
            lat,
            lon,
            address,
            city,
            category,
            is_strict_gluten_free,
            source,
            created_at,
            updated_at,
            notes,
        ),
    )

    conn.commit()
    conn.close()


# ------------------------------
# Select-Funktion (alle Restaurants)
# ------------------------------

def get_all_restaurants():
    """
    Liest alle Restaurants aus der Datenbank aus.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM restaurants")
    rows = cursor.fetchall()

    conn.close()
    return rows


# ------------------------------
# Optionaler Testblock
# Nur ausgeführt, wenn db.py direkt gestartet wird
# ------------------------------

if __name__ == "__main__":
    print("Initialisiere Datenbank...")
    init_db()

    print("Füge Testrestaurant hinzu...")
    insert_restaurant(
        name="Testlokal",
        lat=48.2082,
        lon=16.3738,
        address="Testgasse 1",
        city="Wien",
        category="Restaurant",
        is_strict_gluten_free=1,
        source="Testscript",
        created_at="2025-12-15T12:00:00",
        notes="Nur zu Testzwecken."
    )

    print("Restaurants in DB:")
    for row in get_all_restaurants():
        print(dict(row))
