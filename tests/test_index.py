import app as celimap_app

def test_index_renders_and_counts_results(client, monkeypatch):
    fake_rows = [
        {"name": "Test A", "lat": 48.21, "lon": 16.37, "category": "Restaurant", "address": "Addr", "city": "Wien"},
        {"name": "Test B", "lat": 48.22, "lon": 16.38, "category": "Café", "address": "", "city": "Wien"},
    ]
    monkeypatch.setattr(celimap_app, "get_all_restaurants", lambda: fake_rows)
    monkeypatch.setattr(celimap_app, "haversine_distance_km", lambda *args, **kwargs: 1.0)

    resp = client.get("/?lat=48.2082&lon=16.3738&radius=3&category=all")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "2 Lokale" in html
    assert "Test A" in html
    assert "Test B" in html
