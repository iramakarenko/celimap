# tests/conftest.py
import sys
from pathlib import Path
import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

print("✅ conftest loaded, ROOT_DIR =", ROOT_DIR)
print("✅ sys.path[0:3] =", sys.path[0:3])

@pytest.fixture()
def client():
    import app as celimap_app
    celimap_app.app.config["TESTING"] = True
    with celimap_app.app.test_client() as client:
        yield client
