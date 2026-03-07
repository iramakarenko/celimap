# tests/test_add.py
import app as celimap_app

def test_add_requires_name(client, monkeypatch):
    called = {"inserted": False}

    def fake_insert(**kwargs):
        called["inserted"] = True

    monkeypatch.setattr(celimap_app, "insert_restaurant", fake_insert)

    resp = client.post("/add", data={"name": ""}, follow_redirects=False)
    assert resp.status_code in (301, 302)
    assert called["inserted"] is False

def test_add_with_device_coords_inserts_and_redirects(client, monkeypatch):
    captured = {}

    def fake_insert_restaurant(**kwargs):
        captured.update(kwargs)

    monkeypatch.setattr(celimap_app, "insert_restaurant", fake_insert_restaurant)

    resp = client.post(
        "/add",
        data={
            "name": "Neu",
            "category": "Restaurant",
            "geocode_mode": "device",
            "device_lat": "48.2082",
            "device_lon": "16.3738",
            "redirect_lat": "48.2082",
            "redirect_lon": "16.3738",
            "redirect_radius": "3",
            "redirect_category": "all",
        },
        follow_redirects=False,
    )

    assert resp.status_code in (301, 302)
    # Insert wurde aufgerufen
    assert captured["name"] == "Neu"
    assert float(captured["lat"]) == 48.2082
    assert float(captured["lon"]) == 16.3738
    assert captured["source"] == "Frontend"
