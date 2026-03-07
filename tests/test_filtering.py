import re
import app as celimap_app

def _extract_results_list_html(full_html: str) -> str:
    m = re.search(r'<ul id="results-list"[^>]*>(.*?)</ul>', full_html, flags=re.S)
    assert m, "results-list <ul> not found in HTML"
    return m.group(1)

def _extract_result_names(results_html: str) -> list[str]:
    # greift auf: <div class="result-name">NAME</div>
    return re.findall(r'<div class="result-name">\s*([^<]+?)\s*</div>', results_html, flags=re.S)

def test_index_results_sorted_by_distance(client, monkeypatch):
    fake_rows = [
        {"name": "A", "lat": 1.0, "lon": 1.0, "category": "Restaurant", "address": "", "city": "Wien"},
        {"name": "B", "lat": 2.0, "lon": 2.0, "category": "Restaurant", "address": "", "city": "Wien"},
        {"name": "C", "lat": 3.0, "lon": 3.0, "category": "Restaurant", "address": "", "city": "Wien"},
    ]
    monkeypatch.setattr(celimap_app, "get_all_restaurants", lambda: fake_rows)

    # B am nächsten, dann A, dann C
    dist_map = {1.0: 2.0, 2.0: 0.5, 3.0: 5.0}
    monkeypatch.setattr(
        celimap_app,
        "haversine_distance_km",
        lambda user_lat, user_lon, row_lat, row_lon: dist_map[row_lat],
    )

    resp = client.get("/?lat=48.2082&lon=16.3738&radius=30&category=all")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)

    results_html = _extract_results_list_html(html)
    names = _extract_result_names(results_html)

    assert names == ["B", "A", "C"]
