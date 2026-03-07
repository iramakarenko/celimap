import app as celimap_app

def test_normalize_text_umlauts_and_sharp_s():
    assert celimap_app.normalize_text("Bäckerei") == "backerei"
    assert celimap_app.normalize_text("straße") == "strasse"
    assert celimap_app.normalize_text("  Café  ") == "cafe"

def test_category_key_mapping():
    assert celimap_app.category_key("Café") == "cafe"
    assert celimap_app.category_key("Bäckerei") == "bakery"
    assert celimap_app.category_key("Restaurant") == "restaurant"
    assert celimap_app.category_key("Unbekannt") == "restaurant"

def test_meters_to_text():
    assert celimap_app.meters_to_text(150) == "150 m"
    assert celimap_app.meters_to_text(1000) == "1.0 km"

def test_seconds_to_text():
    assert celimap_app.seconds_to_text(60) == "1 min"
    assert celimap_app.seconds_to_text(3600) == "1 h"
