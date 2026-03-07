import math


def haversine_distance_km(lat1, lon1, lat2, lon2):
    """
    Berechnet die Distanz zwischen zwei Punkten auf der Erde in Kilometern
    anhand der Haversine-Formel.
    Eingabe: Breitengrad und Längengrad in Grad.
    """

    # Erdradius in km
    R = 6371.0

    # Grad in Radiant umrechnen
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    # Haversine-Formel
    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    distance = R * c
    return distance