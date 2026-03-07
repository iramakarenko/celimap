from flask import Flask, render_template, request, redirect, url_for

import folium
import json
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from db import init_db, get_all_restaurants, insert_restaurant
from haversine import haversine_distance_km


app = Flask(__name__)

# -----------------------------
# Konfiguration (leicht anpassbar)
# -----------------------------
DEFAULT_LAT = 48.2082  # Wien
DEFAULT_LON = 16.3738
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OSRM_URL = "https://router.project-osrm.org/route/v1"
USER_AGENT = "CeliMap/1.0 (student project)"


# -----------------------------
# Helpers: Text / Kategorie
# -----------------------------
def normalize_text(value: str | None) -> str:
    """Normalisiert Text: lower, entfernt Akzente, ersetzt ß -> ss."""
    if not value:
        return ""
    text = unicodedata.normalize("NFKD", value.strip().lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return text.replace("ß", "ss")


def category_key(category_value: str | None) -> str:
    """Mapping auf interne Kategorien (cafe/bakery/restaurant)."""
    c = normalize_text(category_value)
    if "cafe" in c or "kaffee" in c:
        return "cafe"
    if "backerei" in c or "baeckerei" in c or "bakery" in c:
        return "bakery"
    return "restaurant"


# -----------------------------
# Helpers: Folium Icons / Format
# -----------------------------
def make_emoji_icon(emoji: str, bg_color: str, border_color: str) -> folium.DivIcon:
    """Kleines Emoji-Icon als DivIcon (für Marker)."""
    html = f"""
    <div style="
        width: 34px; height: 34px; border-radius: 50%;
        background: {bg_color}; border: 2px solid {border_color};
        display: flex; align-items: center; justify-content: center;
        font-size: 18px; line-height: 34px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.25);
        transform: translate(-50%, -50%);
    ">{emoji}</div>
    """
    return folium.DivIcon(html=html)


def icon_for_place(place_category: str | None) -> folium.DivIcon:
    key = category_key(place_category)
    if key == "cafe":
        return make_emoji_icon("☕", "#6FCF97", "#2d8a54")
    if key == "bakery":
        return make_emoji_icon("🥐", "#F2C94C", "#b58900")
    return make_emoji_icon("🍽️", "#EB5757", "#9b2c2c")


def meters_to_text(m) -> str:
    try:
        m = float(m)
    except Exception:
        return ""
    if m >= 1000:
        return f"{round(m/1000.0, 1)} km"
    return f"{int(round(m))} m"


def seconds_to_text(s) -> str:
    try:
        s = float(s)
    except Exception:
        return ""
    total_min = int(round(s / 60.0))
    if total_min < 60:
        return f"{total_min} min"
    h, m = divmod(total_min, 60)
    return f"{h} h" if m == 0 else f"{h} h {m} min"


# -----------------------------
# Geocoding (Nominatim)
# -----------------------------
def geocode_address_nominatim(address_text: str) -> tuple[float, float] | None:
    """Adresse -> (lat, lon) via Nominatim. Gibt None zurück bei Fehlern."""
    if not address_text or not address_text.strip():
        return None

    query = urllib.parse.urlencode({"q": address_text.strip(), "format": "json", "limit": 1})
    url = f"{NOMINATIM_URL}?{query}"

    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None

    if not data:
        return None

    try:
        return float(data[0]["lat"]), float(data[0]["lon"])
    except Exception:
        return None


# -----------------------------
# Routing (OSRM)
# -----------------------------
def build_step_instruction(step: dict) -> str:
    """Erstellt eine kurze deutsche Text-Anweisung aus einem OSRM step."""
    maneuver = step.get("maneuver") or {}
    step_type = (maneuver.get("type") or "").strip().lower()
    modifier = (maneuver.get("modifier") or "").strip().lower()
    road_name = (step.get("name") or "").strip()

    type_map = {
        "depart": "Start",
        "arrive": "Ziel erreicht",
        "turn": "Abbiegen",
        "continue": "Geradeaus",
        "roundabout": "Kreisverkehr",
        "rotary": "Kreisverkehr",
        "roundabout turn": "Kreisverkehr",
        "exit roundabout": "Kreisverkehr verlassen",
    }
    mod_map = {
        "left": "links",
        "right": "rechts",
        "straight": "geradeaus",
        "slight left": "leicht links",
        "slight right": "leicht rechts",
        "sharp left": "scharf links",
        "sharp right": "scharf rechts",
        "uturn": "wenden",
    }

    base = type_map.get(step_type, "Fahren")
    mod = mod_map.get(modifier, modifier)

    if step_type == "depart":
        return f"Start auf {road_name}" if road_name else "Start"
    if step_type == "arrive":
        return "Ziel erreicht"

    if base == "Abbiegen":
        if mod and road_name:
            return f"Abbiegen {mod} auf {road_name}"
        if mod:
            return f"Abbiegen {mod}"
        return f"Abbiegen auf {road_name}" if road_name else "Abbiegen"

    if base == "Geradeaus":
        return f"Geradeaus weiter auf {road_name}" if road_name else "Geradeaus weiter"

    if road_name and mod:
        return f"{base} {mod} auf {road_name}"
    if road_name:
        return f"{base} auf {road_name}"
    if mod:
        return f"{base} {mod}"
    return base


def get_route_osrm_with_steps(
    start_lat: float,
    start_lon: float,
    dest_lat: float,
    dest_lon: float,
    profile: str = "driving",
):
    """
    OSRM Routing inkl. steps.
    Returns: (route_coords_latlon, distance_km, duration_min, steps_list, err_msg)
    """
    base = f"{OSRM_URL}/{profile}/{start_lon},{start_lat};{dest_lon},{dest_lat}"
    params = urllib.parse.urlencode({"overview": "full", "geometries": "geojson", "steps": "true"})
    url = f"{base}?{params}"

    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return None, None, None, [], f"OSRM HTTPError {e.code}"
    except urllib.error.URLError as e:
        return None, None, None, [], f"OSRM URLError {e.reason}"
    except Exception as e:
        return None, None, None, [], f"OSRM Fehler: {e}"

    if data.get("code") and data["code"] != "Ok":
        return None, None, None, [], f"OSRM: {data['code']} ({data.get('message', '')})"

    routes = data.get("routes") or []
    if not routes:
        return None, None, None, [], "OSRM: keine routes"

    r0 = routes[0]
    coords = (r0.get("geometry") or {}).get("coordinates") or []
    if not coords:
        return None, None, None, [], "OSRM: keine geometry coords"

    route_coords_latlon = [(c[1], c[0]) for c in coords]
    distance_km = round(float(r0.get("distance", 0.0)) / 1000.0, 2)
    duration_min = round(float(r0.get("duration", 0.0)) / 60.0, 1)

    steps_list = []
    legs = r0.get("legs") or []
    if legs:
        for st in (legs[0].get("steps") or []):
            steps_list.append(
                {
                    "instruction": build_step_instruction(st),
                    "distance": meters_to_text(st.get("distance", 0)),
                    "duration": seconds_to_text(st.get("duration", 0)),
                }
            )

    return route_coords_latlon, distance_km, duration_min, steps_list, ""


# -----------------------------
# Map Builder
# -----------------------------
def build_map(user_lat: float, user_lon: float, places: list[dict], route_coords=None, route_dest=None):
    m = folium.Map(location=[user_lat, user_lon], zoom_start=14, control_scale=True)

    folium.Marker(
        location=[user_lat, user_lon],
        tooltip="Dein Standort",
        popup="Dein Standort",
        icon=make_emoji_icon("📍", "#56CCF2", "#1f7a99"),
    ).add_to(m)

    if route_coords:
        folium.PolyLine(locations=route_coords, weight=6, opacity=0.9).add_to(m)

        if route_dest:
            folium.Marker(
                location=[route_dest["lat"], route_dest["lon"]],
                tooltip=f"Ziel: {route_dest.get('name') or 'Ziel'}",
                popup=f"<strong>Ziel</strong><br>{route_dest.get('name') or ''}",
                icon=make_emoji_icon("🏁", "#BB6BD9", "#6b2b8a"),
            ).add_to(m)

        try:
            m.fit_bounds(route_coords)
        except Exception:
            pass

    for place in places:
        lat, lon = place.get("lat"), place.get("lon")
        if lat is None or lon is None:
            continue

        name = place.get("name") or "Unbenanntes Lokal"
        category = place.get("category") or "Kategorie unbekannt"
        address = place.get("address") or ""
        distance_km = place.get("distance_km")

        distance_text = f"{distance_km} km" if distance_km is not None else "Distanz unbekannt"

        popup_lines = [f"<strong>{name}</strong>", f"{category}"]
        if address:
            popup_lines.append(address)
        popup_lines.append(f"Entfernung: {distance_text}")

        folium.Marker(
            location=[lat, lon],
            tooltip=name,
            popup=folium.Popup("<br>".join(popup_lines), max_width=260),
            icon=icon_for_place(category),
        ).add_to(m)

    return m


# -----------------------------
# Routes
# -----------------------------
@app.route("/", methods=["GET"])
def index():
    lat_raw = (request.args.get("lat") or "").strip()
    lon_raw = (request.args.get("lon") or "").strip()
    radius_raw = (request.args.get("radius") or "3").strip()
    category = (request.args.get("category") or "all").strip()

    dest_lat_raw = (request.args.get("dest_lat") or "").strip()
    dest_lon_raw = (request.args.get("dest_lon") or "").strip()
    dest_name = (request.args.get("dest_name") or "").strip()
    show_route = (request.args.get("show_route") or "").strip() == "1"

    has_location_params = bool(lat_raw and lon_raw)

    try:
        user_lat = float(lat_raw) if lat_raw else DEFAULT_LAT
        user_lon = float(lon_raw) if lon_raw else DEFAULT_LON
    except ValueError:
        user_lat, user_lon = DEFAULT_LAT, DEFAULT_LON
        has_location_params = False

    try:
        radius = float(radius_raw)
    except ValueError:
        radius = 3.0

    # Restaurants laden + filtern
    results = []
    for row in get_all_restaurants():
        row_lat, row_lon = row["lat"], row["lon"]
        distance_km = haversine_distance_km(user_lat, user_lon, row_lat, row_lon)
        if distance_km > radius:
            continue

        if category.lower() != "all":
            if (row.get("category") or "").lower() != category.lower():
                continue

        place = dict(row)
        place["distance_km"] = round(distance_km, 3)
        results.append(place)

    results.sort(key=lambda r: r.get("distance_km", 999999))

    # optional routing
    route_coords = None
    route_distance_km = None
    route_duration_min = None
    route_steps = []
    route_dest = None
    route_status = ""

    if show_route and dest_lat_raw and dest_lon_raw:
        try:
            dest_lat = float(dest_lat_raw)
            dest_lon = float(dest_lon_raw)

            route_coords, route_distance_km, route_duration_min, route_steps, route_err = (
                get_route_osrm_with_steps(user_lat, user_lon, dest_lat, dest_lon, profile="driving")
            )

            if route_coords:
                route_dest = {"lat": dest_lat, "lon": dest_lon, "name": dest_name}
                route_status = "Route wird angezeigt."
            else:
                route_status = route_err or "Route konnte nicht berechnet werden."
        except ValueError:
            route_status = "Ungültige Ziel-Koordinaten."

    folium_map = build_map(user_lat, user_lon, results, route_coords=route_coords, route_dest=route_dest)
    map_html = folium_map._repr_html_()

    status_message = (
        "Keine Lokale im gewählten Radius gefunden."
        if not results
        else f"{len(results)} Lokale im Umkreis von {radius} km gefunden."
    )

    return render_template(
        "index.html",
        map_html=map_html,
        places=results,
        status_message=status_message,
        current_lat=user_lat,
        current_lon=user_lon,
        current_radius=radius,
        current_category=category,
        has_location_params=has_location_params,
        route_status=route_status,
        route_distance_km=route_distance_km,
        route_duration_min=route_duration_min,
        route_steps=route_steps,
    )


@app.route("/add", methods=["POST"])
def add_place():
    name = (request.form.get("name") or "").strip()
    if not name:
        return redirect(url_for("index"))

    category = (request.form.get("category") or "").strip()
    address = (request.form.get("address") or "").strip()
    city = (request.form.get("city") or "").strip()
    notes = (request.form.get("notes") or "").strip()
    is_strict = 1 if (request.form.get("is_strict_gluten_free") == "on") else 0

    geocode_mode = (request.form.get("geocode_mode") or "device").strip().lower()

    manual_lat = (request.form.get("lat") or "").strip()
    manual_lon = (request.form.get("lon") or "").strip()
    device_lat = (request.form.get("device_lat") or "").strip()
    device_lon = (request.form.get("device_lon") or "").strip()

    lat = lon = None

    # 1) manuell hat Priorität
    if manual_lat and manual_lon:
        try:
            lat, lon = float(manual_lat), float(manual_lon)
        except ValueError:
            lat = lon = None

    # 2) ansonsten: Adresse oder Device
    if lat is None or lon is None:
        if geocode_mode == "address":
            address_text = ", ".join([p for p in [address, city] if p])
            coords = geocode_address_nominatim(address_text)
            if not coords:
                return redirect(url_for("index"))
            lat, lon = coords
        else:
            if not device_lat or not device_lon:
                return redirect(url_for("index"))
            try:
                lat, lon = float(device_lat), float(device_lon)
            except ValueError:
                return redirect(url_for("index"))

    insert_restaurant(
        name=name,
        lat=lat,
        lon=lon,
        address=address or None,
        city=city or None,
        category=category or None,
        is_strict_gluten_free=is_strict,
        source="Frontend",
        created_at=None,
        updated_at=None,
        notes=notes or None,
    )

    return redirect(
        url_for(
            "index",
            lat=(request.form.get("redirect_lat") or "").strip() or None,
            lon=(request.form.get("redirect_lon") or "").strip() or None,
            radius=(request.form.get("redirect_radius") or "3").strip() or None,
            category=(request.form.get("redirect_category") or "all").strip() or None,
        )
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
