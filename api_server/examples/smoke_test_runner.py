import requests
import json
from pathlib import Path

BASE = "http://localhost:8000"
OUT_DIR = Path(__file__).resolve().parents[0]
OUT_DIR.mkdir(parents=True, exist_ok=True)

def save(name, obj):
    path = OUT_DIR / name
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
    print(f"Saved {path}")
    return path

try:
    # Get token
    tresp = requests.post(f"{BASE}/oauth/token", json={"client_id": "my_client", "client_secret": "secret"}, timeout=10)
    tresp.raise_for_status()
    token_json = tresp.json()
    save('token.json', token_json)

    token = token_json.get('access_token')
    headers = {'Authorization': f'Bearer {token}'}

    # Get first customers page
    cresp = requests.get(f"{BASE}/customers", headers=headers, timeout=10)
    cresp.raise_for_status()
    cust_json = cresp.json()
    save('customers_page1.json', cust_json)

    print('Smoke test completed successfully')
except Exception as e:
    print('Smoke test failed:', e)
    raise
