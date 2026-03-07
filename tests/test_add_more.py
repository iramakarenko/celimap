import app as celimap_app

def test_add_device_mode_missing_coords_does_not_insert(client, monkeypatch):
    called = {"inserted": False}
    monkeypatch.setattr(celimap_app, "insert_restaurant", lambda **kw: called.update(inserted=True))

    resp = client.post("/add", data={
        "name": "X",
        "geocode_mode": "device",
        "device_lat": "",
        "device_lon": "",
    }, follow_redirects=False)

    assert resp.status_code in (301, 302)
    assert called["inserted"] is False

def test_add_address_mode_uses_geocode(client, monkeypatch):
    # Geocode mock
    monkeypatch.setattr(celimap_app, "geocode_address_nominatim", lambda addr: (48.2, 16.3))

    captured = {}
    monkeypatch.setattr(celimap_app, "insert_restaurant", lambda **kw: captured.update(kw))

    resp = client.post("/add", data={
        "name": "Via Address",
        "geocode_mode": "address",
        "address": "Teststraße 1",
        "city": "Wien",
        "category": "Restaurant",
    }, follow_redirects=False)

    assert resp.status_code in (301, 302)
    assert float(captured["lat"]) == 48.2
    assert float(captured["lon"]) == 16.3
    assert captured["name"] == "Via Address"

def test_add_manual_lat_lon_take_priority_over_device(client, monkeypatch):
    captured = {}
    monkeypatch.setattr(celimap_app, "insert_restaurant", lambda **kw: captured.update(kw))

    resp = client.post("/add", data={
        "name": "Manual wins",
        "geocode_mode": "device",
        "lat": "48.1111",
        "lon": "16.2222",
        "device_lat": "48.9999",
        "device_lon": "16.9999",
        "category": "Café",
    }, follow_redirects=False)

    assert resp.status_code in (301, 302)
    assert float(captured["lat"]) == 48.1111
    assert float(captured["lon"]) == 16.2222
